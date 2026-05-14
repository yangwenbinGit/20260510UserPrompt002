<template>
  <div>
    <div class="card-style">
      <div class="page-title">选择试卷</div>
      <el-table :data="papers" size="small">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="试卷名称" />
        <el-table-column prop="duration" label="时长(分钟)" width="100" />
        <el-table-column prop="total_score" label="总分" width="80" />
        <el-table-column label="题目数" width="80">
          <template #default="{ row }">{{ row.questions?.length || 0 }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="startExam(row)">开始考试</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <div class="card-style">
      <div class="page-title">我的考试记录</div>
      <el-table :data="records" size="small">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="paper_id" label="试卷ID" width="80" />
        <el-table-column label="得分" width="120">
          <template #default="{ row }">
            <span v-if="row.status === 'completed'">{{ row.score }} / {{ row.total_score }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="cheating_warnings" label="作弊警告" width="100" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'completed' ? 'success' : 'warning'">
              {{ row.status === 'completed' ? '已完成' : '进行中' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button v-if="row.status === 'ongoing'" link type="primary" @click="goExam(row)">继续</el-button>
            <el-button v-else link type="primary" @click="goResult(row)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getPapers, getExamRecords, startExam as startExamApi } from '../api'

const router = useRouter()
const papers = ref([])
const records = ref([])

onMounted(async () => {
  const [pRes, rRes] = await Promise.all([
    getPapers(),
    getExamRecords({ user_id: 2 })
  ])
  papers.value = pRes.data
  records.value = rRes.data
})

const startExam = async (paper) => {
  const res = await startExamApi({ paper_id: paper.id, user_id: 2 })
  router.push(`/exam/${res.data.id}`)
}

const goExam = (record) => {
  router.push(`/exam/${record.id}`)
}

const goResult = (record) => {
  router.push(`/exam-result/${record.id}`)
}
</script>
