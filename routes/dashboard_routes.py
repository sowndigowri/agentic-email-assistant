from flask import Blueprint, jsonify

from services.dashboard_service import (
    get_dashboard_data
)


dashboard_bp = Blueprint(
    "dashboard_api",
    __name__
)


@dashboard_bp.route(
    "/api/dashboard",
    methods=["GET"]
)
def dashboard_data():
    try:
        data = get_dashboard_data()

        return jsonify({
            "success": True,
            "data": data
        }), 200

    except Exception as error:
        return jsonify({
            "success": False,
            "message": "Unable to load dashboard.",
            "error": str(error)
        }), 500