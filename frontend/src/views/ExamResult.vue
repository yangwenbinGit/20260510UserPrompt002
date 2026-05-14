<template>
  <div style="padding: 30px; max-width: 1000px; margin: 0 auto;">
    <div class="result-card">
      <div class="result-header">
        <div class="score-display">
          <div class="score">{{ exam?.score }}</div>
          <div class="total">/ {{ exam?.total_score }}</div>
        </div>
        <div class="result-info">
          <h2>考试结束</h2>
          <p><el-tag :type="scoreType">{{ resultText }}</el-tag></p>
          <p style="margin-top: 10px; color: #909399;">
            正确率：{{ correctRate }}% | 用时：{{ durationText }}
          </p>
          <p v-if="exam?.cheating_warnings > 0" style="color: #f56c6c; margin-top: 10px;">
            ⚠️ 作弊警告：{{ exam.cheating_warnings }}次
          </p>
        </div>
      </div>
    </div>

    <div style="display: flex; gap: 20px; margin-bottom: 20px;">
      <el-button @click="$router.push('/dashboard/exams')">返回考试列表</el-button>
      <el-button type="primary" @click="showAnswers = !showAnswers">
        {{ showAnswers ? '隐藏答案' : '查看答案解析' }}
      </el-button>
    </div>

    <div v-if="showAnswers">
      <div v-for="(q, idx) in questions" :key="q.id" class="answer-card">
        <div class="answer-header">
          <span class="q-num">{{ idx + 1 }}.</span>
          <span class="q-type">{{ typeMap[q.type] }}</span>
          <el-tag :type="isCorrect(q) ? 'success' : 'danger'">
            {{ isCorrect(q) ? '正确' : '错误' }}
          </el-tag>
          <span style="margin-left: auto; color: #909399;">
            {{ isCorrect(q) ? q.score : 0 }}/{{ q.score }}分
          </span>
        </div>
        <div class="q-content">{{ q.content }}</div>
        
        <div v-if="['single', 'multiple'].includes(q.type)" class="q-options">
          <div v-for="(opt, oi) in q.options" :key="oi" class="option-item" :class="getOptionClass(q, oi)">
            <span class="opt-label">{{ String.fromCharCode(65 + oi) }}.</span>
            {{ opt }}
          </div>
        </div>

        <div class="result-section">
          <div><strong>你的答案：</strong>
            <span :class="isCorrect(q) ? 'text-success' : 'text-danger'">
              {{ displayUserAnswer(q) }}
            </span>
          </div>
          <div v-if="!isCorrect(q)"><strong>正确答案：</strong>
            <span class="text-success">{{ displayCorrectAnswer(q) }}</span>
          </div>
          <div v-if="q.analysis" style="margin-top: 10px;">
            <strong>解析：</strong>{{ q.analysis }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getExamDetail } from '../api'

const route = useRoute()
const exam = ref(null)
const questions = ref([])
const showAnswers = ref(false)

const typeMap = { single: '单选题', multiple: '多选题', judge: '判断题', fill: '填空题', short: '简答题' }

const scoreType = computed(() => {
  if (!exam.value) return 'info'
  const rate = exam.value.score / exam.value.total_score
  if (rate >= 0.9) return 'success'
  if (rate >= 0.6) return 'warning'
  return 'danger'
})

const resultText = computed(() => {
  if (!exam.value) return ''
  const rate = exam.value.score / exam.value.total_score
  if (rate >= 0.9) return '优秀'
  if (rate >= 0.8) return '良好'
  if (rate >= 0.6) return '及格'
  return '不及格'
})

const correctRate = computed(() => {
  if (!questions.value.length) return 0
  const correct = questions.value.filter(q => isCorrect(q)).length
  return Math.round((correct / questions.value.length) * 100)
})

const durationText = computed(() => {
  if (!exam.value?.start_time || !exam.value?.end_time) return '-'
  const start = new Date(exam.value.start_time)
  const end = new Date(exam.value.end_time)
  const diff = Math.round((end - start) / 1000)
  const m = Math.floor(diff / 60)
  const s = diff % 60
  return `${m}分${s}秒`
})

const isCorrect = (q) => {
  const user = q.user_answer
  const correct = q.answer
  if (q.type === 'multiple') {
    const u = Array.isArray(user) ? user.sort().join(',') : (user || '').split(',').sort().join(',')
    const c = (correct || '').split(',').sort().join(',')
    return u === c
  }
  if (q.type === 'judge') {
    return String(user) === String(correct)
  }
  if (q.type === 'fill') {
    const normalize = (s) => (s || '').toLowerCase().replace(/\s+/g, '')
    return normalize(user) === normalize(correct)
  }
  return String(user) === String(correct)
}

const displayUserAnswer = (q) => {
  if (q.user_answer === undefined || q.user_answer === null || q.user_answer === '') return '未作答'
  if (['single', 'multiple'].includes(q.type)) {
    const ids = Array.isArray(q.user_answer) ? q.user_answer : [q.user_answer]
    return ids.map(i => q.options[parseInt(i)]).join(', ')
  }
  if (q.type === 'judge') return q.user_answer === 'true' ? '正确' : '错误'
  return q.user_answer
}

const displayCorrectAnswer = (q) => {
  if (['single', 'multiple'].includes(q.type)) {
    return (q.answer || '').split(',').map(i => q.options[parseInt(i)]).join(', ')
  }
  if (q.type === 'judge') return q.answer === 'true' ? '正确' : '错误'
  return q.answer
}

const getOptionClass = (q, oi) => {
  const isSelected = q.type === 'multiple' 
    ? (Array.isArray(q.user_answer) ? q.user_answer : []).includes(String(oi))
    : String(q.user_answer) === String(oi)
  const isCorrect = (q.answer || '').split(',').includes(String(oi))
  if (isCorrect) return 'correct-option'
  if (isSelected && !isCorrect) return 'wrong-option'
  return ''
}

onMounted(async () => {
  const res = await getExamDetail(route.params.id)
  exam.value = res.data.exam
  questions.value = res.data.questions
})
</script>

<style scoped>
.result-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 40px;
  color: #fff;
  margin-bottom: 30px;
}
.result-header {
  display: flex;
  align-items: center;
  gap: 40px;
}
.score-display {
  display: flex;
  align-items: flex-end;
}
.score { font-size: 72px; font-weight: bold; }
.total { font-size: 24px; margin-bottom: 10px; opacity: 0.8; }
.result-info h2 { font-size: 28px; margin: 0 0 10px 0; }
.answer-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 15px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}
.answer-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 1px solid #eee;
}
.q-num { font-weight: bold; font-size: 18px; }
.q-type {
  background: #409EFF;
  color: #fff;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.q-content {
  font-size: 16px;
  line-height: 1.8;
  margin-bottom: 15px;
}
.q-options { margin-bottom: 15px; }
.option-item {
  padding: 8px 12px;
  margin: 5px 0;
  border-radius: 4px;
  border: 1px solid transparent;
}
.option-item.correct-option {
  background: #f0f9eb;
  border-color: #67c23a;
  color: #67c23a;
}
.option-item.wrong-option {
  background: #fef0f0;
  border-color: #f56c6c;
  color: #f56c6c;
}
.opt-label { font-weight: bold; margin-right: 5px; }
.result-section {
  background: #f5f7fa;
  padding: 15px;
  border-radius: 6px;
}
.result-section > div { margin: 8px 0; }
.text-success { color: #67c23a; font-weight: bold; }
.text-danger { color: #f56c6c; font-weight: bold; }
</style>
