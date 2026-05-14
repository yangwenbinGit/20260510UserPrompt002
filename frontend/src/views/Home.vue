<template>
  <div>
    <el-row :gutter="20">
      <el-col :span="6">
        <div class="card-style text-center">
          <div class="count">{{ statCounts.questions }}</div>
          <div class="label">题目总数</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="card-style text-center">
          <div class="count">{{ statCounts.papers }}</div>
          <div class="label">试卷总数</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="card-style text-center">
          <div class="count">{{ statCounts.exams }}</div>
          <div class="label">考试次数</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="card-style text-center">
          <div class="count">{{ avgScore }}</div>
          <div class="label">平均分</div>
        </div>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <div class="card-style">
          <h3 style="margin-bottom: 15px;">最近考试记录</h3>
          <el-table :data="recentExams" size="small">
            <el-table-column prop="paper_name" label="试卷" />
            <el-table-column prop="score" label="得分" />
            <el-table-column prop="total_score" label="总分" />
            <el-table-column prop="status" label="状态">
              <template #default="{ row }">
                <el-tag :type="row.status === 'completed' ? 'success' : 'warning'">
                  {{ row.status === 'completed' ? '已完成' : '进行中' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="card-style">
          <h3 style="margin-bottom: 15px;">可用试卷</h3>
          <el-table :data="papers" size="small">
            <el-table-column prop="name" label="试卷名称" />
            <el-table-column prop="duration" label="时长(分钟)" />
            <el-table-column prop="total_score" label="总分" />
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" size="small" @click="goExam(row)">开始</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getQuestions, getPapers, getExamRecords, startExam } from '../api'

const router = useRouter()
const questions = ref([])
const papers = ref([])
const exams = ref([])

const statCounts = computed(() => ({
  questions: questions.value.length,
  papers: papers.value.length,
  exams: exams.value.length
}))

const avgScore = computed(() => {
  const completed = exams.value.filter(e => e.status === 'completed')
  if (completed.length === 0) return '0'
  const avg = completed.reduce((s, e) => s + (e.score || 0), 0) / completed.length
  return avg.toFixed(1)
})

const recentExams = computed(() => {
  return exams.value.slice(0, 5).map(e => ({ ...e, paper_name: '试卷#' + e.paper_id }))
})

onMounted(async () => {
  const [qRes, pRes, eRes] = await Promise.all([
    getQuestions(),
    getPapers(),
    getExamRecords({ user_id: 2 })
  ])
  questions.value = qRes.data
  papers.value = pRes.data
  exams.value = eRes.data
})

const goExam = async (paper) => {
  const res = await startExam({ paper_id: paper.id, user_id: 2 })
  router.push(`/exam/${res.data.id}`)
}
</script>

<style scoped>
.text-center { text-align: center; }
.count { font-size: 32px; font-weight: bold; color: #409EFF; }
.label { margin-top: 10px; color: #909399; }
</style>
