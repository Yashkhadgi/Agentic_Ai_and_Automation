"""
run.py — Entry point to start the Flask development server.

Usage:
    python run.py
"""

from main import create_app

app = create_app()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  🤖 AI Customer Support Platform")
    print("  Running on: http://127.0.0.1:5000")
    print("  Health check: GET http://127.0.0.1:5000/")
    print("=" * 60 + "\n")

    app.run(debug=True, host="0.0.0.0", port=5000)
