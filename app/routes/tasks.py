"""Task CRUD routes."""

from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify

from ..models import db, Task, Meeting

bp = Blueprint("tasks", __name__)


@bp.route("/")
def list_tasks():
    status_filter = request.args.get("status", "")
    priority_filter = request.args.get("priority", "")

    query = db.session.query(Task)
    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority_filter:
        query = query.filter(Task.priority == priority_filter)

    # Priority ordering: critical > high > medium > low
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    tasks = query.all()
    tasks.sort(key=lambda t: (priority_order.get(t.priority, 9), t.due_date or datetime.max.date()))

    return render_template(
        "tasks/list.html",
        tasks=tasks,
        statuses=Task.STATUSES,
        priorities=Task.PRIORITIES,
        status_filter=status_filter,
        priority_filter=priority_filter,
    )


@bp.route("/new", methods=["GET", "POST"])
def new_task():
    meetings = db.session.query(Meeting).order_by(Meeting.meeting_date.desc()).all()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Title is required.", "error")
            return render_template("tasks/form.html", task=None, meetings=meetings, statuses=Task.STATUSES, priorities=Task.PRIORITIES)

        due_date = None
        due_str = request.form.get("due_date", "")
        if due_str:
            try:
                due_date = datetime.strptime(due_str, "%Y-%m-%d").date()
            except ValueError:
                pass

        source_id = request.form.get("source_meeting_id", "")
        task = Task(
            title=title,
            description=request.form.get("description", "").strip(),
            priority=request.form.get("priority", "medium"),
            owner=request.form.get("owner", "").strip(),
            due_date=due_date,
            status=request.form.get("status", "new"),
            source_meeting_id=int(source_id) if source_id else None,
            notes=request.form.get("notes", "").strip(),
        )
        db.session.add(task)
        db.session.commit()
        flash(f'Task "{task.title}" created.', "success")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/form.html", task=None, meetings=meetings, statuses=Task.STATUSES, priorities=Task.PRIORITIES)


@bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id: int):
    task = db.session.get(Task, task_id)
    if not task:
        flash("Task not found.", "error")
        return redirect(url_for("tasks.list_tasks"))

    meetings = db.session.query(Meeting).order_by(Meeting.meeting_date.desc()).all()

    if request.method == "POST":
        task.title = request.form.get("title", task.title).strip()
        task.description = request.form.get("description", "").strip()
        task.priority = request.form.get("priority", task.priority)
        task.owner = request.form.get("owner", "").strip()
        task.status = request.form.get("status", task.status)
        task.notes = request.form.get("notes", "").strip()

        due_str = request.form.get("due_date", "")
        if due_str:
            try:
                task.due_date = datetime.strptime(due_str, "%Y-%m-%d").date()
            except ValueError:
                pass
        else:
            task.due_date = None

        source_id = request.form.get("source_meeting_id", "")
        task.source_meeting_id = int(source_id) if source_id else None

        db.session.commit()
        flash("Task updated.", "success")
        return redirect(url_for("tasks.list_tasks"))

    return render_template("tasks/form.html", task=task, meetings=meetings, statuses=Task.STATUSES, priorities=Task.PRIORITIES)


@bp.route("/<int:task_id>/status", methods=["POST"])
def update_status(task_id: int):
    """Quick status update — used by inline buttons and JSON API."""
    task = db.session.get(Task, task_id)
    if not task:
        if request.is_json:
            return jsonify({"error": "not found"}), 404
        flash("Task not found.", "error")
        return redirect(url_for("tasks.list_tasks"))

    new_status = request.form.get("status") or (request.get_json() or {}).get("status")
    if new_status in Task.STATUSES:
        task.status = new_status
        db.session.commit()
        if request.is_json:
            return jsonify({"status": task.status})
        flash(f'Task marked as "{new_status}".', "success")
    else:
        flash("Invalid status.", "error")

    return redirect(request.referrer or url_for("tasks.list_tasks"))


@bp.route("/<int:task_id>/complete", methods=["POST"])
def complete_task(task_id: int):
    """One-click complete."""
    task = db.session.get(Task, task_id)
    if task:
        task.status = "done"
        db.session.commit()
        flash(f'"{task.title}" marked complete.', "success")
    return redirect(request.referrer or url_for("tasks.list_tasks"))


@bp.route("/<int:task_id>/delete", methods=["POST"])
def delete_task(task_id: int):
    task = db.session.get(Task, task_id)
    if task:
        db.session.delete(task)
        db.session.commit()
        flash("Task deleted.", "info")
    return redirect(url_for("tasks.list_tasks"))
