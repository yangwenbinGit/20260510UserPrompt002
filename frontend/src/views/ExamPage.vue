<template>
  <div class="exam-container">
    <div v-if="loading" class="loading-container">
      <el-loading text="加载中..." />
    </div>
    
    <div v-else-if="questions.length === 0" class="empty-container">
      <el-empty description="暂无题目，请先创建试卷">
        <el-button type="primary" @click="$router.push('/dashboard/papers')">返回试卷管理</el-button>
      </el-empty>
    </div>

    <template v-else>
      <el-dialog v-model="warningVisible" title="警告" width="400px" :close-on-click-modal="false" :close-on-press-escape="false" show-close="false">
        <p style="color: #f56c6c; font-size: 16px;">检测到您离开了考试页面！</p>
        <p>警告次数：{{ warningCount }}</p>
        <p>多次警告可能导致考试无效。</p>
        <template #footer>
          <el-button type="primary" @click="handleWarningClose">我知道了</el-button>
        </template>
      </el-dialog>

      <el-dialog v-model="confirmVisible" title="确认提交" width="400px">
        <p>确定要提交试卷吗？</p>
        <p>已答题：{{ answeredCount }} / {{ questions.length }}</p>
        <template #footer>
          <el-button @click="confirmVisible = false">继续答题</el-button>
          <el-button type="primary" @click="doSubmit">确认提交</el-button>
        </template>
      </el-dialog>

      <div class="exam-header">
        <div class="exam-title">{{ paper?.name || '考试' }}</div>
        <div class="exam-timer" :class="{ 'time-warning': remainingSeconds < 300 }">
          <el-icon><Clock /></el-icon>
          {{ formatTime(remainingSeconds) }}
        </div>
      </div>

      <div class="exam-body">
        <div class="question-area">
          <div v-for="(q, idx) in questions" :key="q.id" class="question-card" :style="{ display: currentIdx === idx ? 'block' : 'none' }">
            <div class="q-header">
              <span class="q-num">{{ idx + 1 }} / {{ questions.length }}</span>
              <span class="q-type">{{ typeMap[q.type] }}</span>
              <span class="q-score">（{{ q.score }}分）</span>
            </div>
            <div class="q-content">
              {{ q.content }}
              <img v-if="q.image" :src="q.image" style="max-width: 400px; margin-top: 10px;" />
              <pre v-if="q.code_snippet" class="code-block">{{ q.code_snippet }}</pre>
            </div>

            <div v-if="q.type === 'single'" class="q-options">
              <el-radio-group v-model="answers[q.id]">
                <div v-for="(opt, oi) in q.options" :key="oi" class="option-item">
                  <el-radio :label="String(oi)">
                    <span class="opt-label">{{ String.fromCharCode(65 + oi) }}.</span>
                    {{ opt }}
                  </el-radio>
                </div>
              </el-radio-group>
            </div>

            <div v-else-if="q.type === 'multiple'" class="q-options">
              <el-checkbox-group v-model="answers[q.id]">
                <div v-for="(opt, oi) in q.options" :key="oi" class="option-item">
                  <el-checkbox :label="String(oi)">
                    <span class="opt-label">{{ String.fromCharCode(65 + oi) }}.</span>
                    {{ opt }}
                  </el-checkbox>
                </div>
              </el-checkbox-group>
            </div>

            <div v-else-if="q.type === 'judge'" class="q-options">
              <el-radio-group v-model="answers[q.id]">
                <el-radio label="true">正确</el-radio>
                <el-radio label="false">错误</el-radio>
              </el-radio-group>
            </div>

            <div v-else-if="q.type === 'fill'" class="q-options">
              <el-input v-model="answers[q.id]" placeholder="请输入答案" />
            </div>

            <div v-else-if="q.type === 'short'" class="q-options">
              <el-input v-model="answers[q.id]" type="textarea" :rows="6" placeholder="请输入答案" />
            </div>

            <div class="q-nav">
              <el-button :disabled="currentIdx === 0" @click="currentIdx--">上一题</el-button>
              <el-button :disabled="currentIdx === questions.length - 1" type="primary" @click="currentIdx++">下一题</el-button>
              <el-button type="success" style="margin-left: auto;" @click="confirmVisible = true">
                <el-icon><Upload /></el-icon>交卷
              </el-button>
            </div>
          </div>
        </div>

        <div class="answer-sheet">
          <div class="sheet-title">答题卡</div>
          <div class="sheet-grid">
            <div
              v-for="(q, idx) in questions"
              :key="q.id"
              class="sheet-item"
              :class="{
                'current': currentIdx === idx,
                'answered': isAnswered(q),
                'marked': markedQuestions.includes(q.id)
              }"
              @click="currentIdx = idx"
            >
              {{ idx + 1 }}
            </div>
          </div>
          <div class="sheet-legend">
            <span><span class="dot answered"></span>已答</span>
            <span><span class="dot"></span>未答</span>
            <span><span class="dot current"></span>当前</span>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getExamQuestions, saveExamAnswers, submitExam } from '../api'

const router = useRouter()
const route = useRoute()
const examId = route.params.id

const loading = ref(true)
const paper = ref(null)
const questions = ref([])
const answers = reactive({})
const currentIdx = ref(0)
const warningCount = ref(0)
const warningVisible = ref(false)
const confirmVisible = ref(false)
const markedQuestions = ref([])
const remainingSeconds = ref(0)

let timer = null
let saveTimer = null
let originalDuration = 0

const typeMap = { single: '单选题', multiple: '多选题', judge: '判断题', fill: '填空题', short: '简答题' }

const formatTime = (s) => {
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  const sec = s % 60
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}`
}

const isAnswered = (q) => {
  const ans = answers[q.id]
  if (Array.isArray(ans)) return ans.length > 0
  return ans !== undefined && ans !== null && ans !== ''
}

const answeredCount = computed(() => questions.value.filter(q => isAnswered(q)).length)

const loadExam = async () => {
  loading.value = true
  try {
    const res = await getExamQuestions(examId)
    paper.value = res.data.paper
    questions.value = res.data.questions || []
    originalDuration = res.data.paper.duration * 60
    
    const stored = localStorage.getItem(`exam_${examId}`)
    if (stored) {
      const data = JSON.parse(stored)
      if (data.answers) {
        Object.keys(data.answers).forEach(key => {
          answers[key] = data.answers[key]
        })
      }
      const elapsed = Math.floor((Date.now() - data.startTime) / 1000)
      remainingSeconds.value = Math.max(0, originalDuration - elapsed)
    } else {
      remainingSeconds.value = originalDuration
      localStorage.setItem(`exam_${examId}`, JSON.stringify({ answers: {}, startTime: Date.now() }))
    }
  } catch (e) {
    console.error('加载考试失败:', e)
    ElMessage.error('加载考试失败')
  } finally {
    loading.value = false
  }
}

const startTimer = () => {
  timer = setInterval(() => {
    if (remainingSeconds.value > 0) {
      remainingSeconds.value--
      if (remainingSeconds.value <= 0) {
        doSubmit()
      }
    }
  }, 1000)
}

const startAutoSave = () => {
  saveTimer = setInterval(() => {
    saveToServer()
    localStorage.setItem(`exam_${examId}`, JSON.stringify({ 
      answers: { ...answers }, 
      startTime: Date.now() - (originalDuration - remainingSeconds.value) * 1000 
    }))
  }, 30000)
}

const saveToServer = async () => {
  try {
    await saveExamAnswers(examId, { answers: { ...answers } })
  } catch (e) {
    console.error('自动保存失败:', e)
  }
}

const handleVisibilityChange = () => {
  if (document.hidden) {
    warningCount.value++
    warningVisible.value = true
    saveExamAnswers(examId, { answers: { ...answers }, cheating_warning: true })
  }
}

const handleCopy = (e) => {
  e.preventDefault()
  ElMessage.warning('考试期间禁止复制！')
}

const handlePaste = (e) => {
  e.preventDefault()
  ElMessage.warning('考试期间禁止粘贴！')
}

const handleContextMenu = (e) => {
  e.preventDefault()
}

const handleWarningClose = () => {
  warningVisible.value = false
  if (warningCount.value >= 3) {
    ElMessageBox.confirm('警告次数过多，确定要继续吗？', '警告', { type: 'warning' }).catch(() => doSubmit())
  }
}

const doSubmit = async () => {
  clearInterval(timer)
  clearInterval(saveTimer)
  await saveToServer()
  const res = await submitExam(examId)
  localStorage.removeItem(`exam_${examId}`)
  ElMessage.success('交卷成功！')
  router.push(`/exam-result/${examId}`)
}

onMounted(async () => {
  await loadExam()
  if (questions.value.length > 0) {
    startTimer()
    startAutoSave()
  }
  document.addEventListener('visibilitychange', handleVisibilityChange)
  document.addEventListener('copy', handleCopy)
  document.addEventListener('paste', handlePaste)
  document.addEventListener('contextmenu', handleContextMenu)
})

onBeforeUnmount(() => {
  clearInterval(timer)
  clearInterval(saveTimer)
  document.removeEventListener('visibilitychange', handleVisibilityChange)
  document.removeEventListener('copy', handleCopy)
  document.removeEventListener('paste', handlePaste)
  document.removeEventListener('contextmenu', handleContextMenu)
})
</script>

<style scoped>
.exam-container {
  min-height: 100vh;
  background: #f5f7fa;
}
.loading-container, .empty-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}
.exam-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  padding: 15px 30px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: sticky;
  top: 0;
  z-index: 100;
}
.exam-title { font-size: 20px; font-weight: bold; }
.exam-timer {
  font-size: 24px;
  font-family: monospace;
  display: flex;
  align-items: center;
  gap: 8px;
}
.time-warning { color: #ffeb3b; animation: blink 1s infinite; }
@keyframes blink { 50% { opacity: 0.5; } }
.exam-body {
  display: flex;
  padding: 20px;
  gap: 20px;
}
.question-area { flex: 1; }
.question-card {
  background: #fff;
  border-radius: 8px;
  padding: 25px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}
.q-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee;
}
.q-num { font-size: 18px; font-weight: bold; color: #409EFF; }
.q-type {
  background: #409EFF;
  color: #fff;
  padding: 3px 10px;
  border-radius: 4px;
  font-size: 12px;
}
.q-score { color: #f56c6c; }
.q-content {
  font-size: 16px;
  line-height: 1.8;
  margin-bottom: 25px;
}
.code-block {
  background: #282c34;
  color: #abb2bf;
  padding: 15px;
  border-radius: 6px;
  margin-top: 10px;
  font-family: 'Consolas', monospace;
}
.q-options {
  margin-bottom: 30px;
}
.option-item {
  margin: 12px 0;
  padding: 10px 15px;
  border-radius: 6px;
  transition: background 0.2s;
}
.option-item:hover { background: #f5f7fa; }
.opt-label { font-weight: bold; margin-right: 8px; }
.q-nav {
  display: flex;
  gap: 10px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}
.answer-sheet {
  width: 280px;
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
  height: fit-content;
  position: sticky;
  top: 80px;
}
.sheet-title {
  font-weight: bold;
  text-align: center;
  margin-bottom: 15px;
  padding-bottom: 10px;
  border-bottom: 1px solid #eee;
}
.sheet-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
}
.sheet-item {
  width: 40px;
  height: 40px;
  border: 1px solid #dcdfe6;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}
.sheet-item:hover { border-color: #409EFF; }
.sheet-item.current { border-color: #409EFF; background: #ecf5ff; color: #409EFF; }
.sheet-item.answered { background: #67c23a; color: #fff; border-color: #67c23a; }
.sheet-legend {
  margin-top: 20px;
  display: flex;
  justify-content: space-around;
  font-size: 12px;
}
.dot {
  display: inline-block;
  width: 12px;
  height: 12px;
  border-radius: 3px;
  margin-right: 5px;
  border: 1px solid #dcdfe6;
}
.dot.answered { background: #67c23a; border-color: #67c23a; }
.dot.current { background: #ecf5ff; border-color: #409EFF; }
</style>
