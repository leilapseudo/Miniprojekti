from app import app
import db_helper

if __name__ == "__main__":
    with app.app_context():
        db_helper.create_missing_tables()
    app.run(port=5001, host="0.0.0.0", debug=True)
