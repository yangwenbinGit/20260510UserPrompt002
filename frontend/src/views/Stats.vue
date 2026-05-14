<template>
  <div>
    <el-row :gutter="20">
      <el-col :span="12">
        <div class="card-style">
          <h3 style="margin-bottom: 15px;">知识点掌握度</h3>
          <div ref="chartRef" style="width: 100%; height: 350px;"></div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="card-style">
          <h3 style="margin-bottom: 15px;">考试排名</h3>
          <el-select v-model="selectedPaper" placeholder="选择试卷" @change="loadRankings" style="width: 100%; margin-bottom: 15px;">
            <el-option label="全部试卷" :value="null" />
            <el-option v-for="p in papers" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
          <el-table :data="rankings" size="small">
            <el-table-column prop="rank" label="排名" width="80">
              <template #default="{ row }">
                <span v-if="row.rank === 1" style="color: #f59e0b; font-weight: bold;">🏆</span>
                <span v-else-if="row.rank === 2" style="color: #6b7280; font-weight: bold;">🥈</span>
                <span v-else-if="row.rank === 3" style="color: #cd7f32; font-weight: bold;">🥉</span>
                <span v-else>{{ row.rank }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="username" label="用户" />
            <el-table-column label="分数">
              <template #default="{ row }">{{ row.score }} / {{ row.total_score }}</template>
            </el-table-column>
            <el-table-column label="百分位">
              <template #default="{ row }">{{ row.percentile.toFixed(1) }}%</template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
    
    <div class="card-style" style="margin-top: 20px;">
      <h3 style="margin-bottom: 15px;">错题本</h3>
      <el-table :data="wrongAnswers" size="small">
        <el-table-column label="题型" width="80">
          <template #default="{ row }">{{ typeMap[row.type] }}</template>
        </el-table-column>
        <el-table-column prop="content" label="题目" show-overflow-tooltip />
        <el-table-column label="你的答案" width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <el-tag type="danger" size="small">{{ row.user_answer || '未作答' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="正确答案" width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <el-tag type="success" size="small">{{ displayAnswer(row) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="paper_name" label="来源试卷" width="150" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { getPapers, getRankings, getKnowledgeStats, getWrongAnswers } from '../api'

const chartRef = ref(null)
let chart = null
const papers = ref([])
const rankings = ref([])
const knowledgeData = ref([])
const wrongAnswers = ref([])
const selectedPaper = ref(null)

const typeMap = { single: '单选', multiple: '多选', judge: '判断', fill: '填空', short: '简答' }

const displayAnswer = (row) => {
  if (['single', 'multiple'].includes(row.type)) {
    const opts = row.options || []
    return row.answer?.split(',').map(i => opts[parseInt(i)]).join(', ') || row.answer
  }
  if (row.type === 'judge') return row.answer === 'true' ? '正确' : '错误'
  return row.answer
}

const loadRankings = async () => {
  const res = await getRankings({ paper_id: selectedPaper.value })
  rankings.value = res.data
}

const initChart = () => {
  if (!chartRef.value) return
  chart = echarts.init(chartRef.value)
  const names = knowledgeData.value.map(d => d.name)
  const values = knowledgeData.value.map(d => d.value)
  
  chart.setOption({
    tooltip: {},
    radar: {
      indicator: names.map(n => ({ name: n, max: 100 }))
    },
    series: [{
      type: 'radar',
      data: [{ value: values, name: '掌握度' }],
      areaStyle: { opacity: 0.3 }
    }]
  })
}

onMounted(async () => {
  const [pRes, kRes, wRes] = await Promise.all([
    getPapers(),
    getKnowledgeStats({ user_id: 2 }),
    getWrongAnswers({ user_id: 2 })
  ])
  papers.value = pRes.data
  knowledgeData.value = kRes.data
  wrongAnswers.value = wRes.data
  await loadRankings()
  setTimeout(initChart, 100)
})

onBeforeUnmount(() => {
  chart?.dispose()
})
</script>
