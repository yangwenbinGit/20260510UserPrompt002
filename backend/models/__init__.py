from datetime import datetime

def create_models(db):
    class User(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(80), unique=True, nullable=False)
        password = db.Column(db.String(120), nullable=False)
        role = db.Column(db.String(20), default='student')
        created_at = db.Column(db.DateTime, default=datetime.utcnow)

    class Subject(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        chapters = db.relationship('Chapter', backref='subject', lazy=True, cascade='all, delete-orphan')

    class Chapter(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)

    class Question(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        type = db.Column(db.String(20), nullable=False)
        content = db.Column(db.Text, nullable=False)
        image = db.Column(db.Text)
        code_snippet = db.Column(db.Text)
        options = db.Column(db.Text)
        answer = db.Column(db.Text, nullable=False)
        analysis = db.Column(db.Text)
        difficulty = db.Column(db.String(20), nullable=False)
        subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
        chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'))
        knowledge_points = db.Column(db.Text)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)

    class Paper(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(200), nullable=False)
        type = db.Column(db.String(20), nullable=False)
        subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
        duration = db.Column(db.Integer, nullable=False)
        total_score = db.Column(db.Float, default=100)
        questions = db.Column(db.Text, nullable=False)
        is_random = db.Column(db.Boolean, default=False)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)

    class ExamRecord(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
        paper_id = db.Column(db.Integer, db.ForeignKey('paper.id'), nullable=False)
        answers = db.Column(db.Text)
        score = db.Column(db.Float)
        total_score = db.Column(db.Float)
        start_time = db.Column(db.DateTime, default=datetime.utcnow)
        end_time = db.Column(db.DateTime)
        status = db.Column(db.String(20), default='ongoing')
        cheating_warnings = db.Column(db.Integer, default=0)
        wrong_answers = db.Column(db.Text)

    class AnswerRecord(db.Model):
        id = db.Column(db.Integer, primary_key=True)
        exam_record_id = db.Column(db.Integer, db.ForeignKey('exam_record.id'), nullable=False)
        question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
        user_answer = db.Column(db.Text)
        is_correct = db.Column(db.Boolean)
        score = db.Column(db.Float)
        need_review = db.Column(db.Boolean, default=False)

    return User, Subject, Chapter, Question, Paper, ExamRecord, AnswerRecord
