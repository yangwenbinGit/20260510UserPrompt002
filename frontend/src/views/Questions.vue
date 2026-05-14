<template>
  <div>
    <div class="card-style">
      <div style="display: flex; justify-content: space-between; margin-bottom: 15px;">
        <div>
          <el-select v-model="filter.subject_id" placeholder="科目" clearable @change="loadQuestions" style="width: 120px; margin-right: 10px;">
            <el-option v-for="s in subjects" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
          <el-select v-model="filter.type" placeholder="题型" clearable @change="loadQuestions" style="width: 120px; margin-right: 10px;">
            <el-option label="单选题" value="single" />
            <el-option label="多选题" value="multiple" />
            <el-option label="判断题" value="judge" />
            <el-option label="填空题" value="fill" />
            <el-option label="简答题" value="short" />
          </el-select>
          <el-select v-model="filter.difficulty" placeholder="难度" clearable @change="loadQuestions" style="width: 120px;">
            <el-option label="简单" value="easy" />
            <el-option label="中等" value="medium" />
            <el-option label="困难" value="hard" />
          </el-select>
        </div>
        <el-button type="primary" @click="dialogVisible = true; editMode = false">
          <el-icon><Plus /></el-icon>新增题目
        </el-button>
      </div>
      
      <el-table :data="questions" size="small">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="题型" width="80">
          <template #default="{ row }">{{ typeMap[row.type] }}</template>
        </el-table-column>
        <el-table-column prop="content" label="题目内容" show-overflow-tooltip />
        <el-table-column label="难度" width="80">
          <template #default="{ row }">
            <el-tag :type="diffType[row.difficulty]">{{ diffMap[row.difficulty] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button link type="primary" @click="editQuestion(row)">编辑</el-button>
            <el-button link type="danger" @click="delQuestion(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialogVisible" :title="editMode ? '编辑题目' : '新增题目'" width="800px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="题型" required>
          <el-select v-model="form.type" style="width: 100%;">
            <el-option label="单选题" value="single" />
            <el-option label="多选题" value="multiple" />
            <el-option label="判断题" value="judge" />
            <el-option label="填空题" value="fill" />
            <el-option label="简答题" value="short" />
          </el-select>
        </el-form-item>
        <el-form-item label="科目" required>
          <el-select v-model="form.subject_id" style="width: 100%;" @change="loadChapters">
            <el-option v-for="s in subjects" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="章节">
          <el-select v-model="form.chapter_id" style="width: 100%;" clearable>
            <el-option v-for="c in chapters" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度" required>
          <el-radio-group v-model="form.difficulty">
            <el-radio value="easy">简单</el-radio>
            <el-radio value="medium">中等</el-radio>
            <el-radio value="hard">困难</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="题目内容" required>
          <el-input v-model="form.content" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="图片">
          <el-upload
            action="#"
            :auto-upload="false"
            :on-change="handleImageChange"
            :limit="1"
            accept="image/*"
          >
            <el-button type="primary">上传图片</el-button>
          </el-upload>
          <img v-if="form.image" :src="form.image" style="max-width: 200px; margin-top: 10px;" />
        </el-form-item>
        <el-form-item label="代码片段">
          <el-input v-model="form.code_snippet" type="textarea" :rows="4" placeholder="可选" />
        </el-form-item>
        <el-form-item v-if="['single', 'multiple'].includes(form.type)" label="选项">
          <div v-for="(opt, idx) in form.options" :key="idx" style="margin-bottom: 8px;">
            <el-input v-model="form.options[idx]" style="width: 400px; margin-right: 10px;" :placeholder="'选项 ' + (idx + 1)" />
            <el-button v-if="form.options.length > 2" link type="danger" @click="form.options.splice(idx, 1)">删除</el-button>
          </div>
          <el-button link type="primary" @click="form.options.push('')">+ 添加选项</el-button>
        </el-form-item>
        <el-form-item label="答案" required>
          <template v-if="form.type === 'single'">
            <el-select v-model="form.answer" style="width: 200px;">
              <el-option v-for="(opt, idx) in form.options" :key="idx" :label="'选项 ' + (idx + 1)" :value="String(idx)" />
            </el-select>
          </template>
          <template v-else-if="form.type === 'multiple'">
            <el-select v-model="multiAnswer" multiple style="width: 100%;" @change="onMultiChange">
              <el-option v-for="(opt, idx) in form.options" :key="idx" :label="'选项 ' + (idx + 1)" :value="String(idx)" />
            </el-select>
          </template>
          <template v-else-if="form.type === 'judge'">
            <el-radio-group v-model="form.answer">
              <el-radio value="true">正确</el-radio>
              <el-radio value="false">错误</el-radio>
            </el-radio-group>
          </template>
          <template v-else>
            <el-input v-model="form.answer" />
          </template>
        </el-form-item>
        <el-form-item label="解析">
          <el-input v-model="form.analysis" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="知识点">
          <el-input v-model="knowledgeStr" placeholder="多个知识点用逗号分隔" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveQuestion">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getSubjects, getQuestions, createQuestion, updateQuestion, deleteQuestion } from '../api'

const subjects = ref([])
const chapters = ref([])
const questions = ref([])
const dialogVisible = ref(false)
const editMode = ref(false)
const multiAnswer = ref([])
const filter = reactive({ subject_id: null, type: '', difficulty: '' })

const typeMap = { single: '单选', multiple: '多选', judge: '判断', fill: '填空', short: '简答' }
const diffMap = { easy: '简单', medium: '中等', hard: '困难' }
const diffType = { easy: 'success', medium: 'warning', hard: 'danger' }

const initForm = () => ({
  id: null, type: 'single', subject_id: null, chapter_id: null,
  difficulty: 'easy', content: '', image: '', code_snippet: '',
  options: ['', ''], answer: '', analysis: '', knowledge_points: []
})

const form = reactive(initForm())

const knowledgeStr = computed({
  get: () => form.knowledge_points?.join(','),
  set: (v) => form.knowledge_points = v.split(',').map(s => s.trim()).filter(Boolean)
})

const loadQuestions = async () => {
  const res = await getQuestions(filter)
  questions.value = res.data
}

const loadChapters = async (sid) => {
  const subj = subjects.value.find(s => s.id === sid)
  chapters.value = subj?.chapters || []
}

onMounted(async () => {
  const res = await getSubjects()
  subjects.value = res.data
  await loadQuestions()
})

const editQuestion = (row) => {
  editMode.value = true
  Object.assign(form, row)
  form.options = row.options || ['', '']
  if (form.type === 'multiple') {
    multiAnswer.value = form.answer?.split(',') || []
  }
  dialogVisible.value = true
}

const onMultiChange = (val) => {
  form.answer = val.join(',')
}

const handleImageChange = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => { form.image = e.target.result }
  reader.readAsDataURL(file.raw)
}

const saveQuestion = async () => {
  if (!form.content || !form.answer || !form.subject_id) {
    ElMessage.warning('请填写必填项')
    return
  }
  if (editMode.value) {
    await updateQuestion(form.id, form)
    ElMessage.success('更新成功')
  } else {
    await createQuestion(form)
    ElMessage.success('创建成功')
  }
  dialogVisible.value = false
  Object.assign(form, initForm())
  await loadQuestions()
}

const delQuestion = async (row) => {
  await ElMessageBox.confirm('确认删除？')
  await deleteQuestion(row.id)
  ElMessage.success('删除成功')
  await loadQuestions()
}
</script>
