<template>
  <div class="card-style">
    <div class="page-title">创建试卷</div>
    <el-form :model="form" label-width="120px">
      <el-form-item label="试卷名称" required>
        <el-input v-model="form.name" style="width: 400px;" />
      </el-form-item>
      <el-form-item label="科目" required>
        <el-select v-model="form.subject_id" style="width: 200px;" @change="loadQuestions">
          <el-option v-for="s in subjects" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="考试时长" required>
        <el-input-number v-model="form.duration" :min="10" :max="300" /> 分钟
      </el-form-item>
      <el-form-item label="组卷方式">
        <el-radio-group v-model="form.is_random">
          <el-radio :label="false">手动组卷</el-radio>
          <el-radio :label="true">自动组卷</el-radio>
        </el-radio-group>
      </el-form-item>
      
      <div v-if="form.is_random" class="card-style" style="background: #f9f9f9;">
        <h4 style="margin-bottom: 15px;">自动组卷规则</h4>
        <el-form-item label="题目总数">
          <el-input-number v-model="form.total" :min="1" :max="100" />
        </el-form-item>
        <el-form-item label="每题分值">
          <el-input-number v-model="form.score_per_question" :min="1" :max="100" />
        </el-form-item>
        <el-form-item label="题型分布">
          <div style="display: flex; gap: 15px; flex-wrap: wrap;">
            <div v-for="t in types" :key="t.value">
              <span>{{ t.label }}:</span>
              <el-input-number v-model="form.rules.by_type[t.value]" :min="0" size="small" />
            </div>
          </div>
        </el-form-item>
      </div>
      
      <div v-else class="card-style" style="background: #f9f9f9;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
          <h4>选择题目（已选 {{ form.questions.length }} 题）</h4>
          <div>
            <el-select v-model="filter.type" placeholder="题型" clearable style="width: 100px; margin-right: 10px;">
              <el-option v-for="t in types" :key="t.value" :label="t.label" :value="t.value" />
            </el-select>
            <el-select v-model="filter.difficulty" placeholder="难度" clearable style="width: 100px;">
              <el-option label="简单" value="easy" />
              <el-option label="中等" value="medium" />
              <el-option label="困难" value="hard" />
            </el-select>
          </div>
        </div>
        <el-table :data="filteredQuestions" size="small" max-height="400">
          <el-table-column type="selection" width="55" :selectable="isSelectable" @select="onSelect" @select-all="onSelectAll" />
          <el-table-column label="题型" width="80"><template #default="{ row }">{{ typeMap[row.type] }}</template></el-table-column>
          <el-table-column prop="content" label="题目" show-overflow-tooltip />
          <el-table-column label="难度" width="80"><template #default="{ row }"><el-tag size="small">{{ diffMap[row.difficulty] }}</el-tag></template></el-table-column>
          <el-table-column label="分值" width="120">
            <template #default="{ row }">
              <el-input-number v-model="scoreMap[row.id]" :min="1" :max="100" size="small" />
            </template>
          </el-table-column>
        </el-table>
      </div>
      
      <el-form-item style="margin-top: 20px;">
        <el-button @click="$router.back()">取消</el-button>
        <el-button type="primary" @click="savePaper">保存试卷</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSubjects, getQuestions, createPaper } from '../api'

const router = useRouter()
const subjects = ref([])
const allQuestions = ref([])
const scoreMap = reactive({})
const filter = reactive({ type: '', difficulty: '' })

const types = [
  { label: '单选题', value: 'single' },
  { label: '多选题', value: 'multiple' },
  { label: '判断题', value: 'judge' },
  { label: '填空题', value: 'fill' },
  { label: '简答题', value: 'short' }
]
const typeMap = { single: '单选', multiple: '多选', judge: '判断', fill: '填空', short: '简答' }
const diffMap = { easy: '简单', medium: '中等', hard: '困难' }

const form = reactive({
  name: '',
  subject_id: null,
  duration: 60,
  is_random: false,
  questions: [],
  total: 10,
  score_per_question: 10,
  rules: { by_type: {}, by_difficulty: {} }
})

const filteredQuestions = computed(() => {
  let qs = allQuestions.value
  if (filter.type) qs = qs.filter(q => q.type === filter.type)
  if (filter.difficulty) qs = qs.filter(q => q.difficulty === filter.difficulty)
  return qs
})

const isSelectable = (row) => {
  return form.questions.some(q => q.id === row.id) || true
}

const ensureScore = (id) => {
  if (scoreMap[id] === undefined) {
    scoreMap[id] = 10
  }
  return scoreMap[id]
}

const onSelect = (selection, row) => {
  const idx = form.questions.findIndex(q => q.id === row.id)
  if (idx > -1) {
    form.questions.splice(idx, 1)
  } else {
    form.questions.push({ id: row.id, score: ensureScore(row.id) })
  }
}

const onSelectAll = (selection) => {
  form.questions = selection.map(row => ({ id: row.id, score: ensureScore(row.id) }))
}

onMounted(async () => {
  const res = await getSubjects()
  subjects.value = res.data
})

const loadQuestions = async (sid) => {
  const res = await getQuestions({ subject_id: sid })
  allQuestions.value = res.data
}

const savePaper = async () => {
  if (!form.name || !form.subject_id) {
    ElMessage.warning('请填写试卷名称和科目')
    return
  }
  if (!form.is_random && form.questions.length === 0) {
    ElMessage.warning('请至少选择一道题目')
    return
  }
  await createPaper(form)
  ElMessage.success('试卷创建成功')
  router.push('/dashboard/papers')
}
</script>
