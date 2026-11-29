from flask import Blueprint, jsonify

from app.database import repositories

student_bp = Blueprint("students", __name__, url_prefix="/api/students")


@student_bp.get("/<student_id>")
def get_student(student_id):
    profile = repositories.get_student(student_id)
    if not profile:
        return jsonify({"error": "Student not found"}), 404
    return jsonify(profile)


@student_bp.get("/classes")
def get_classes():
    classes = repositories.get_indexed_classes()
    if not classes:
        classes = [6, 7, 8]
    return jsonify({"classes": classes})


@student_bp.get("/subjects/<int:class_level>")
def get_subjects(class_level):
    if class_level not in {6, 7, 8}:
        return jsonify({"error": "class_level must be 6, 7, or 8"}), 400
    return jsonify({"class_level": class_level, "subjects": repositories.get_subjects(class_level)})
