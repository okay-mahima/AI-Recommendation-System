
"""
AI Career Recommendation System

"""

from pathlib import Path
import os

from flask import Flask, jsonify, request

from model import (
    CAREERS,
    SKILLS,
    INTERESTS,
    recommend,
    evaluate
)


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = Flask(
    __name__,
    static_folder=str(FRONTEND_DIR),
    static_url_path=""
)


# -----------------------------------
# HOME ROUTE - FRONTEND
# -----------------------------------

@app.route("/", methods=["GET"])
def home():
    return app.send_static_file("index.html")


# -----------------------------------
# API 1 - GET SKILLS AND INTERESTS
# -----------------------------------

@app.route("/api/options", methods=["GET"])
def options():

    return jsonify({
        "skills": SKILLS,
        "interests": INTERESTS
    })


# -----------------------------------
# API 2 - CAREER RECOMMENDATIONS
# -----------------------------------

@app.route("/api/recommend", methods=["POST"])
def api_recommend():

    try:

        data = request.get_json(silent=True) or {}

        skills = data.get("skills", [])
        interests = data.get("interests", [])

        # Validate input
        if not isinstance(skills, list) or not isinstance(interests, list):
            return jsonify({
                "error": "Skills and interests must be lists."
            }), 400

        chosen = skills + interests

        if not chosen:
            return jsonify({
                "error": "Select at least one skill or interest."
            }), 400

        # Generate recommendations
        results = [
            r for r in recommend(",".join(map(str, chosen)))
            if float(r["Match %"]) > 0
        ][:3]

        # Add career details
        formatted_results = []

        for result in results:

            career_name = result["Career"]

            if career_name not in CAREERS:
                continue

            _, _, education, courses, roadmap = CAREERS[career_name]

            result.update({
                "education": education,
                "courses": courses,
                "roadmap": roadmap.split(" > "),
                "Match %": float(result["Match %"])
            })

            formatted_results.append(result)

        return jsonify({
            "results": formatted_results
        })

    except Exception as e:

        app.logger.exception("Career recommendation failed")

        return jsonify({
            "error": "Unable to generate recommendations. Please try again."
        }), 500


# -----------------------------------
# API 3 - MODEL EVALUATION
# -----------------------------------

@app.route("/api/evaluation", methods=["GET"])
def api_evaluation():

    try:

        evaluation_results = evaluate()

        return jsonify({
            key: float(value)
            for key, value in evaluation_results.items()
        })

    except Exception:

        app.logger.exception("Model evaluation failed")

        return jsonify({
            "error": "Unable to evaluate the model."
        }), 500


# -----------------------------------
# API 4 - HEALTH CHECK
# -----------------------------------

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "success",
        "message": "AI Career Recommendation API is running"
    })


# -----------------------------------
# ERROR HANDLERS
# -----------------------------------

@app.errorhandler(404)
def not_found(error):

    if request.path.startswith("/api/"):
        return jsonify({
            "error": "API endpoint not found."
        }), 404

    return jsonify({
        "error": "Page not found."
    }), 404


@app.errorhandler(500)
def internal_error(error):

    return jsonify({
        "error": "Internal server error."
    }), 500


# -----------------------------------
# RUN APPLICATION
# -----------------------------------

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
