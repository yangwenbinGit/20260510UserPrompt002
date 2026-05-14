from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exam_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'exam-secret-key-2024'

db = SQLAlchemy(app)

from models import create_models
User, Subject, Chapter, Question, Paper, ExamRecord, AnswerRecord = create_models(db)

def init_data():
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password='123456', role='admin')
        student = User(username='student', password='123456', role='student')
        db.session.add_all([admin, student])
        db.session.commit()
    
    math = Subject.query.filter_by(name='高等数学').first()
    python = Subject.query.filter_by(name='Python编程').first()
    
    if not math:
        math = Subject(name='高等数学')
        db.session.add(math)
    if not python:
        python = Subject(name='Python编程')
        db.session.add(python)
    db.session.commit()
    
    math_ch1 = Chapter.query.filter_by(name='函数与极限', subject_id=math.id).first()
    math_ch2 = Chapter.query.filter_by(name='导数与微分', subject_id=math.id).first()
    python_ch1 = Chapter.query.filter_by(name='Python基础', subject_id=python.id).first()
    python_ch2 = Chapter.query.filter_by(name='Python高级', subject_id=python.id).first()
    
    if not math_ch1:
        math_ch1 = Chapter(name='函数与极限', subject_id=math.id)
        db.session.add(math_ch1)
    if not math_ch2:
        math_ch2 = Chapter(name='导数与微分', subject_id=math.id)
        db.session.add(math_ch2)
    if not python_ch1:
        python_ch1 = Chapter(name='Python基础', subject_id=python.id)
        db.session.add(python_ch1)
    if not python_ch2:
        python_ch2 = Chapter(name='Python高级', subject_id=python.id)
        db.session.add(python_ch2)
    db.session.commit()
    
    if not Question.query.first():
        questions = [
            Question(type='single', content='以下哪个是Python的内置数据类型？', options='["列表", "数组", "矩阵", "链表"]', answer='0', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='数据类型'),
            Question(type='single', content='Python中，以下哪个函数用于获取列表长度？', options='["size()", "length()", "len()", "count()"]', answer='2', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='内置函数'),
            Question(type='single', content='Python中，print(3 + 4 * 2)的结果是？', options='["14", "11", "24", "10"]', answer='1', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='运算符'),
            Question(type='single', content='Python中，以下哪个是正确的变量名？', options='["123abc", "my-var", "my_var", "class"]', answer='2', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='变量命名'),
            Question(type='single', content='Python中，如何创建一个空集合？', options='["{}", "set()", "[]", "()"]', answer='1', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='数据类型'),
            Question(type='single', content='Python中，range(5)返回的序列是？', options='["0,1,2,3,4", "1,2,3,4,5", "0,1,2,3,4,5", "1,2,3,4"]', answer='0', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='内置函数'),
            Question(type='multiple', content='以下哪些是Python的不可变数据类型？', options='["元组", "字符串", "列表", "整数"]', answer='0,1,3', difficulty='medium', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='数据类型'),
            Question(type='multiple', content='以下哪些是Python的循环语句？', options='["for", "while", "loop", "foreach"]', answer='0,1', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='循环'),
            Question(type='judge', content='Python中的列表索引从1开始。', answer='false', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='列表操作'),
            Question(type='judge', content='Python是一种解释型语言。', answer='true', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='Python基础'),
            Question(type='judge', content='Python中，"a" + "b"的结果是"ab"。', answer='true', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='字符串'),
            Question(type='judge', content='Python支持多继承。', answer='true', difficulty='medium', subject_id=python.id, chapter_id=python_ch2.id, knowledge_points='面向对象'),
            Question(type='fill', content='Python中定义函数使用______关键字。', answer='def', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='函数定义'),
            Question(type='fill', content='Python中导入模块使用______关键字。', answer='import', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='模块'),
            Question(type='fill', content='Python中，获取输入使用______()函数。', answer='input', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='内置函数'),
            Question(type='fill', content='Python中，类型转换使用______()函数将字符串转为整数。', answer='int', difficulty='easy', subject_id=python.id, chapter_id=python_ch1.id, knowledge_points='类型转换'),
            Question(type='single', content='函数f(x)=x²在x=0处的极限是？', options='["0", "1", "不存在", "无穷大"]', answer='0', difficulty='easy', subject_id=math.id, chapter_id=math_ch1.id, knowledge_points='极限'),
            Question(type='single', content='sin(x)的导数是？', options='["cos(x)", "-cos(x)", "sin(x)", "-sin(x)"]', answer='0', difficulty='medium', subject_id=math.id, chapter_id=math_ch2.id, knowledge_points='导数'),
            Question(type='single', content='x³的导数是？', options='["x²", "3x²", "3x", "2x³"]', answer='1', difficulty='easy', subject_id=math.id, chapter_id=math_ch2.id, knowledge_points='导数'),
            Question(type='single', content='常数的导数是？', options='["1", "0", "无穷大", "不存在"]', answer='1', difficulty='easy', subject_id=math.id, chapter_id=math_ch2.id, knowledge_points='导数'),
            Question(type='single', content='e^x的导数是？', options='["e^x", "xe^(x-1)", "ln(x)", "不存在"]', answer='0', difficulty='medium', subject_id=math.id, chapter_id=math_ch2.id, knowledge_points='导数'),
            Question(type='judge', content='所有连续函数都可导。', answer='false', difficulty='medium', subject_id=math.id, chapter_id=math_ch2.id, knowledge_points='连续与可导'),
            Question(type='judge', content='可导函数一定连续。', answer='true', difficulty='medium', subject_id=math.id, chapter_id=math_ch2.id, knowledge_points='连续与可导'),
            Question(type='judge', content='x=0处的极限存在，当且仅当左右极限都存在且相等。', answer='true', difficulty='easy', subject_id=math.id, chapter_id=math_ch1.id, knowledge_points='极限'),
        ]
        db.session.add_all(questions)
        db.session.commit()
    
    if not Paper.query.first():
        python_qs = Question.query.filter_by(subject_id=python.id).all()
        math_qs = Question.query.filter_by(subject_id=math.id).all()
        
        python_paper = Paper(
            name='Python基础测试卷',
            type='exam',
            subject_id=python.id,
            duration=30,
            total_score=80,
            questions=json.dumps([{'id': q.id, 'score': 10} for q in python_qs]),
            is_random=False
        )
        math_paper = Paper(
            name='高等数学基础卷',
            type='exam',
            subject_id=math.id,
            duration=30,
            total_score=30,
            questions=json.dumps([{'id': q.id, 'score': 10} for q in math_qs]),
            is_random=False
        )
        db.session.add_all([python_paper, math_paper])
        db.session.commit()

from routes import create_routes
create_routes(app, db, User, Subject, Chapter, Question, Paper, ExamRecord, AnswerRecord, init_data)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_data()
    app.run(debug=True, port=5000, host='0.0.0.0')
