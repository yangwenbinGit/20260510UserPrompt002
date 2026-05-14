<template>
  <div>
    <div class="card-style">
      <div style="display: flex; justify-content: space-between; margin-bottom: 15px;">
        <span class="page-title" style="margin: 0;">试卷列表</span>
        <el-button type="primary" @click="$router.push('/dashboard/papers/create')">
          <el-icon><Plus /></el-icon>创建试卷
        </el-button>
      </div>
      <el-table :data="papers" size="small">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="试卷名称" />
        <el-table-column label="题型" width="100">
          <template #default="{ row }"><el-tag>{{ row.is_random ? '随机' : '固定' }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="duration" label="时长(分钟)" width="100" />
        <el-table-column prop="total_score" label="总分" width="80" />
        <el-table-column label="题目数" width="80">
          <template #default="{ row }">{{ row.questions?.length || 0 }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button link type="primary" @click="goExam(row)">开始考试</el-button>
            <el-button link type="danger" @click="delPaper(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getPapers, deletePaper, startExam } from '../api'

const router = useRouter()
const papers = ref([])

const loadPapers = async () => {
  const res = await getPapers()
  papers.value = res.data
}

onMounted(loadPapers)

const goExam = async (paper) => {
  const res = await startExam({ paper_id: paper.id, user_id: 2 })
  router.push(`/exam/${res.data.id}`)
}

const delPaper = async (row) => {
  await ElMessageBox.confirm('确认删除？')
  await deletePaper(row.id)
  ElMessage.success('删除成功')
  await loadPapers()
}
</script>
