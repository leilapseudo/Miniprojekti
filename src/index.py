from app import app
import db_helper as db_helper

if __name__ == "__main__":
    with app.app_context():
        if "refs" not in db_helper.tables():
            db_helper.setup_db()
    app.run(port=5001, host="0.0.0.0", debug=True)
