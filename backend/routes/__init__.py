from flask import jsonify, request
from datetime import datetime, timedelta
import json
import random
import re

def normalize_answer(ans):
    if not ans:
        return ''
    return re.sub(r'\s+', '', str(ans)).lower()

def create_routes(app, db, User, Subject, Chapter, Question, Paper, ExamRecord, AnswerRecord, init_data):
    
    def serialize(obj):
        if isinstance(obj, User):
            return {'id': obj.id, 'username': obj.username, 'role': obj.role}
        if isinstance(obj, Subject):
            return {'id': obj.id, 'name': obj.name, 'chapters': [serialize(c) for c in obj.chapters]}
        if isinstance(obj, Chapter):
            return {'id': obj.id, 'name': obj.name, 'subject_id': obj.subject_id}
        if isinstance(obj, Question):
            return {
                'id': obj.id, 'type': obj.type, 'content': obj.content,
                'image': obj.image, 'code_snippet': obj.code_snippet,
                'options': json.loads(obj.options) if obj.options else [],
                'answer': obj.answer, 'analysis': obj.analysis,
                'difficulty': obj.difficulty, 'subject_id': obj.subject_id,
                'chapter_id': obj.chapter_id,
                'knowledge_points': obj.knowledge_points.split(',') if obj.knowledge_points else [],
                'created_at': obj.created_at.isoformat() if obj.created_at else None
            }
        if isinstance(obj, Paper):
            return {
                'id': obj.id, 'name': obj.name, 'type': obj.type,
                'subject_id': obj.subject_id, 'duration': obj.duration,
                'total_score': obj.total_score,
                'questions': json.loads(obj.questions) if obj.questions else [],
                'is_random': obj.is_random,
                'created_at': obj.created_at.isoformat() if obj.created_at else None
            }
        if isinstance(obj, ExamRecord):
            return {
                'id': obj.id, 'user_id': obj.user_id, 'paper_id': obj.paper_id,
                'answers': json.loads(obj.answers) if obj.answers else {},
                'score': obj.score, 'total_score': obj.total_score,
                'start_time': obj.start_time.isoformat() if obj.start_time else None,
                'end_time': obj.end_time.isoformat() if obj.end_time else None,
                'status': obj.status, 'cheating_warnings': obj.cheating_warnings,
                'wrong_answers': json.loads(obj.wrong_answers) if obj.wrong_answers else []
            }
        return None

    @app.route('/api/login', methods=['POST'])
    def login():
        data = request.json
        user = User.query.filter_by(username=data['username'], password=data['password']).first()
        if user:
            return jsonify({'success': True, 'user': serialize(user)})
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401

    @app.route('/api/subjects', methods=['GET'])
    def get_subjects():
        subjects = Subject.query.all()
        return jsonify([serialize(s) for s in subjects])

    @app.route('/api/subjects', methods=['POST'])
    def create_subject():
        data = request.json
        subject = Subject(name=data['name'])
        db.session.add(subject)
        db.session.commit()
        return jsonify(serialize(subject))

    @app.route('/api/subjects/<int:id>', methods=['DELETE'])
    def delete_subject(id):
        subject = Subject.query.get_or_404(id)
        db.session.delete(subject)
        db.session.commit()
        return jsonify({'success': True})

    @app.route('/api/chapters', methods=['POST'])
    def create_chapter():
        data = request.json
        chapter = Chapter(name=data['name'], subject_id=data['subject_id'])
        db.session.add(chapter)
        db.session.commit()
        return jsonify(serialize(chapter))

    @app.route('/api/chapters/<int:id>', methods=['DELETE'])
    def delete_chapter(id):
        chapter = Chapter.query.get_or_404(id)
        db.session.delete(chapter)
        db.session.commit()
        return jsonify({'success': True})

    @app.route('/api/questions', methods=['GET'])
    def get_questions():
        query = Question.query
        if request.args.get('subject_id'):
            query = query.filter_by(subject_id=request.args.get('subject_id', type=int))
        if request.args.get('chapter_id'):
            query = query.filter_by(chapter_id=request.args.get('chapter_id', type=int))
        if request.args.get('type'):
            query = query.filter_by(type=request.args.get('type'))
        if request.args.get('difficulty'):
            query = query.filter_by(difficulty=request.args.get('difficulty'))
        questions = query.all()
        return jsonify([serialize(q) for q in questions])

    @app.route('/api/questions/<int:id>', methods=['GET'])
    def get_question(id):
        question = Question.query.get_or_404(id)
        return jsonify(serialize(question))

    @app.route('/api/questions', methods=['POST'])
    def create_question():
        data = request.json
        question = Question(
            type=data['type'], content=data['content'],
            image=data.get('image'), code_snippet=data.get('code_snippet'),
            options=json.dumps(data.get('options', [])),
            answer=data['answer'], analysis=data.get('analysis'),
            difficulty=data['difficulty'], subject_id=data['subject_id'],
            chapter_id=data.get('chapter_id'),
            knowledge_points=','.join(data.get('knowledge_points', []))
        )
        db.session.add(question)
        db.session.commit()
        return jsonify(serialize(question))

    @app.route('/api/questions/<int:id>', methods=['PUT'])
    def update_question(id):
        question = Question.query.get_or_404(id)
        data = request.json
        question.type = data.get('type', question.type)
        question.content = data.get('content', question.content)
        question.image = data.get('image', question.image)
        question.code_snippet = data.get('code_snippet', question.code_snippet)
        question.options = json.dumps(data.get('options', [])) if 'options' in data else question.options
        question.answer = data.get('answer', question.answer)
        question.analysis = data.get('analysis', question.analysis)
        question.difficulty = data.get('difficulty', question.difficulty)
        question.subject_id = data.get('subject_id', question.subject_id)
        question.chapter_id = data.get('chapter_id', question.chapter_id)
        question.knowledge_points = ','.join(data.get('knowledge_points', [])) if 'knowledge_points' in data else question.knowledge_points
        db.session.commit()
        return jsonify(serialize(question))

    @app.route('/api/questions/<int:id>', methods=['DELETE'])
    def delete_question(id):
        question = Question.query.get_or_404(id)
        db.session.delete(question)
        db.session.commit()
        return jsonify({'success': True})

    def generate_random_questions(config, Question):
        query = Question.query.filter_by(subject_id=config['subject_id'])
        if config.get('chapter_id'):
            query = query.filter_by(chapter_id=config['chapter_id'])
        
        total = config.get('total', 10)
        avg_score = config.get('score_per_question', 10)
        rules = config.get('rules', {})
        by_type = rules.get('by_type', {})
        
        all_questions = query.all()
        if not all_questions:
            return []
        
        type_map = {}
        for q in all_questions:
            type_map.setdefault(q.type, []).append(q)
        
        selected = []
        if by_type and any(count > 0 for count in by_type.values()):
            for qtype, count in by_type.items():
                if count <= 0:
                    continue
                pool = type_map.get(qtype, [])
                if len(pool) >= count:
                    selected.extend(random.sample(pool, count))
                elif pool:
                    selected.extend(pool)
        else:
            if len(all_questions) <= total:
                selected = list(all_questions)
            else:
                selected = random.sample(all_questions, total)
        
        random.shuffle(selected)
        return [{'id': q.id, 'score': avg_score} for q in selected]

    @app.route('/api/papers', methods=['GET'])
    def get_papers():
        papers = Paper.query.all()
        return jsonify([serialize(p) for p in papers])

    @app.route('/api/papers/<int:id>', methods=['GET'])
    def get_paper(id):
        paper = Paper.query.get_or_404(id)
        return jsonify(serialize(paper))

    @app.route('/api/papers', methods=['POST'])
    def create_paper():
        data = request.json
        if data.get('is_random'):
            questions = generate_random_questions(data, Question)
        else:
            questions = [{'id': q['id'], 'score': q.get('score', 10)} for q in data['questions']]
        
        total_score = sum(q['score'] for q in questions)
        paper = Paper(
            name=data['name'], type=data.get('type', 'exam'), subject_id=data['subject_id'],
            duration=data['duration'], total_score=total_score,
            questions=json.dumps(questions), is_random=data.get('is_random', False)
        )
        db.session.add(paper)
        db.session.commit()
        return jsonify(serialize(paper))

    @app.route('/api/papers/<int:id>', methods=['DELETE'])
    def delete_paper(id):
        paper = Paper.query.get_or_404(id)
        db.session.delete(paper)
        db.session.commit()
        return jsonify({'success': True})

    @app.route('/api/exams/start', methods=['POST'])
    def start_exam():
        data = request.json
        paper = Paper.query.get_or_404(data['paper_id'])
        user_id = data.get('user_id', 2)
        
        existing = ExamRecord.query.filter_by(user_id=user_id, paper_id=paper.id, status='ongoing').first()
        if existing:
            return jsonify(serialize(existing))
        
        exam = ExamRecord(
            user_id=user_id, paper_id=paper.id, answers=json.dumps({}),
            total_score=paper.total_score
        )
        db.session.add(exam)
        db.session.commit()
        return jsonify(serialize(exam))

    @app.route('/api/exams/<int:id>/questions', methods=['GET'])
    def get_exam_questions(id):
        exam = ExamRecord.query.get_or_404(id)
        paper = Paper.query.get_or_404(exam.paper_id)
        paper_data = serialize(paper)
        
        question_ids = [q['id'] for q in paper_data['questions']]
        questions = Question.query.filter(Question.id.in_(question_ids)).all()
        q_map = {q.id: serialize(q) for q in questions}
        
        result = []
        for pq in paper_data['questions']:
            if pq['id'] in q_map:
                q = q_map[pq['id']].copy()
                q.pop('answer', None)
                q.pop('analysis', None)
                q['score'] = pq['score']
                result.append(q)
        
        paper_info = {
            'id': paper.id, 'name': paper.name, 'duration': paper.duration,
            'total_score': paper.total_score
        }
        
        return jsonify({
            'exam': serialize(exam),
            'paper': paper_info,
            'questions': result
        })

    @app.route('/api/exams/<int:id>/save', methods=['POST'])
    def save_exam_answers(id):
        exam = ExamRecord.query.get_or_404(id)
        data = request.json
        exam.answers = json.dumps(data.get('answers', {}))
        if data.get('cheating_warning'):
            exam.cheating_warnings = (exam.cheating_warnings or 0) + 1
        db.session.commit()
        return jsonify({'success': True})

    @app.route('/api/exams/<int:id>/submit', methods=['POST'])
    def submit_exam(id):
        exam = ExamRecord.query.get_or_404(id)
        paper = Paper.query.get_or_404(exam.paper_id)
        
        answers = json.loads(exam.answers) if exam.answers else {}
        paper_data = json.loads(paper.questions)
        
        total_score = 0
        wrong_answers = []
        
        for pq in paper_data:
            qid = str(pq['id'])
            score = pq['score']
            user_ans = answers.get(qid)
            
            question = Question.query.get(pq['id'])
            if not question:
                continue
            
            is_correct = False
            need_review = False
            
            if question.type in ['single', 'judge']:
                is_correct = str(user_ans) == str(question.answer)
            elif question.type == 'multiple':
                correct_ids = set(question.answer.split(',')) if question.answer else set()
                user_ids = set(str(user_ans).split(',')) if user_ans else set()
                is_correct = correct_ids == user_ids
            elif question.type == 'fill':
                correct = normalize_answer(question.answer)
                user = normalize_answer(user_ans) if user_ans else ''
                is_correct = correct == user
            elif question.type == 'short':
                need_review = True
                is_correct = False
            
            if is_correct:
                total_score += score
            else:
                wrong_answers.append({
                    'question_id': pq['id'],
                    'user_answer': user_ans,
                    'correct_answer': question.answer,
                    'score': score,
                    'type': question.type
                })
            
            record = AnswerRecord(
                exam_record_id=exam.id, question_id=pq['id'],
                user_answer=str(user_ans) if user_ans else None,
                is_correct=is_correct, score=score if is_correct else 0,
                need_review=need_review
            )
            db.session.add(record)
        
        exam.score = total_score
        exam.status = 'completed'
        exam.end_time = datetime.utcnow()
        exam.wrong_answers = json.dumps(wrong_answers)
        db.session.commit()
        
        return jsonify(serialize(exam))

    @app.route('/api/exams', methods=['GET'])
    def get_exam_records():
        user_id = request.args.get('user_id', type=int)
        query = ExamRecord.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        records = query.order_by(ExamRecord.start_time.desc()).all()
        return jsonify([serialize(r) for r in records])

    @app.route('/api/exams/<int:id>', methods=['GET'])
    def get_exam_detail(id):
        exam = ExamRecord.query.get_or_404(id)
        paper = Paper.query.get(exam.paper_id)
        paper_data = json.loads(paper.questions)
        
        question_ids = [q['id'] for q in paper_data]
        questions = Question.query.filter(Question.id.in_(question_ids)).all()
        q_map = {q.id: serialize(q) for q in questions}
        
        answers = json.loads(exam.answers) if exam.answers else {}
        
        result = []
        for pq in paper_data:
            if pq['id'] in q_map:
                q = q_map[pq['id']].copy()
                q['user_answer'] = answers.get(str(pq['id']))
                q['score'] = pq['score']
                result.append(q)
        
        return jsonify({
            'exam': serialize(exam),
            'questions': result
        })

    @app.route('/api/stats/rankings', methods=['GET'])
    def get_rankings():
        paper_id = request.args.get('paper_id', type=int)
        query = ExamRecord.query.filter_by(status='completed')
        if paper_id:
            query = query.filter_by(paper_id=paper_id)
        
        records = query.order_by(ExamRecord.score.desc()).all()
        users = User.query.all()
        user_map = {u.id: u.username for u in users}
        
        rankings = []
        for i, r in enumerate(records):
            rankings.append({
                'rank': i + 1,
                'username': user_map.get(r.user_id, 'Unknown'),
                'score': r.score,
                'total_score': r.total_score,
                'percentile': ((len(records) - i) / len(records)) * 100 if records else 0
            })
        
        return jsonify(rankings)

    @app.route('/api/stats/knowledge', methods=['GET'])
    def get_knowledge_stats():
        user_id = request.args.get('user_id', type=int, default=2)
        records = ExamRecord.query.filter_by(user_id=user_id, status='completed').all()
        
        knowledge_stats = {}
        
        for record in records:
            ans_records = AnswerRecord.query.filter_by(exam_record_id=record.id).all()
            for ans in ans_records:
                q = Question.query.get(ans.question_id)
                if not q:
                    continue
                points = q.knowledge_points.split(',') if q.knowledge_points else []
                for kp in points:
                    if kp not in knowledge_stats:
                        knowledge_stats[kp] = {'total': 0, 'correct': 0}
                    knowledge_stats[kp]['total'] += 1
                    if ans.is_correct:
                        knowledge_stats[kp]['correct'] += 1
        
        result = []
        for kp, stats in knowledge_stats.items():
            if stats['total'] > 0:
                result.append({
                    'name': kp,
                    'value': round((stats['correct'] / stats['total']) * 100, 1)
                })
        
        return jsonify(result)

    @app.route('/api/stats/wrong-answers', methods=['GET'])
    def get_wrong_answers():
        user_id = request.args.get('user_id', type=int, default=2)
        records = ExamRecord.query.filter_by(user_id=user_id, status='completed').all()
        
        wrongs = []
        for record in records:
            exam_answers = json.loads(record.wrong_answers) if record.wrong_answers else []
            paper = Paper.query.get(record.paper_id)
            for wa in exam_answers:
                q = Question.query.get(wa['question_id'])
                if q:
                    qs = serialize(q)
                    qs['user_answer'] = wa['user_answer']
                    qs['paper_name'] = paper.name if paper else '未知'
                    wrongs.append(qs)
        
        return jsonify(wrongs)
