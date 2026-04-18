from flask import Flask, jsonify, render_template, request

from pipeline.graph import run_langgraph_pipeline
from subscriptions import add_subscriber, get_subscribers, remove_subscriber


app = Flask(__name__)


@app.route("/")
def index():
    """Serve the frontend page."""
    return render_template("index.html")


@app.route("/run", methods=["POST"])
def run_pipeline():
    """Manually trigger the AI news pipeline."""
    try:
        result = run_langgraph_pipeline()
        return jsonify(
            {
                "message": "Email sent successfully",
                "details": result,
            }
        )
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
