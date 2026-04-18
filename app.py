import secrets

from flask import Flask, jsonify, render_template, request

from config import Config
from pipeline.graph import run_langgraph_pipeline
from subscriptions import add_subscriber, get_subscribers, remove_subscriber


app = Flask(__name__)


def build_pipeline_response():
    """Run the pipeline and return a consistent JSON payload."""
    result = run_langgraph_pipeline()
    return jsonify(
        {
            "message": "Email sent successfully",
            "details": result,
        }
    )


@app.route("/")
def index():
    """Serve the frontend page."""
    return render_template("index.html")


@app.route("/run", methods=["POST"])
def run_pipeline():
    """Manually trigger the AI news pipeline."""
    try:
        return build_pipeline_response()
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/cron", methods=["GET"])
def run_cron_pipeline():
    """
    Protected route for Vercel Cron Jobs.

    Set CRON_SECRET in Vercel. The cron request must include:
    Authorization: Bearer <CRON_SECRET>
    """
    auth_header = request.headers.get("Authorization", "")

    if not Config.CRON_SECRET:
        return jsonify({"error": "CRON_SECRET is not configured."}), 500

    expected_header = f"Bearer {Config.CRON_SECRET}"
    if not secrets.compare_digest(auth_header, expected_header):
        return jsonify({"error": "Unauthorized"}), 401

    try:
        return build_pipeline_response()
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/subscribers", methods=["GET"])
def list_subscribers():
    """Return all saved subscriber email addresses."""
    return jsonify({"subscribers": get_subscribers()})


@app.route("/subscribers", methods=["POST"])
def create_subscriber():
    """Add a new subscriber email address."""
    payload = request.get_json(silent=True) or {}
    email = (payload.get("email") or "").strip()

    try:
        subscribers = add_subscriber(email)
        return jsonify(
            {
                "message": "Subscriber added successfully",
                "subscribers": subscribers,
            }
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/subscribers/<path:email>", methods=["DELETE"])
def delete_subscriber(email):
    """Remove a subscriber email address."""
    try:
        subscribers = remove_subscriber(email)
        return jsonify(
            {
                "message": "Subscriber removed successfully",
                "subscribers": subscribers,
            }
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    app.run(debug=True)
