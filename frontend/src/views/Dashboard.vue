<template>
  <el-container>
    <el-aside width="220px" class="aside-bg">
      <div class="logo">考试系统</div>
      <el-menu :default-active="activeMenu" router background-color="#304156" text-color="#bfcbd9" active-text-color="#409EFF">
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-menu-item index="/dashboard/questions">
          <el-icon><Document /></el-icon>
          <span>题库管理</span>
        </el-menu-item>
        <el-menu-item index="/dashboard/papers">
          <el-icon><Tickets /></el-icon>
          <span>试卷管理</span>
        </el-menu-item>
        <el-menu-item index="/dashboard/exams">
          <el-icon><Edit /></el-icon>
          <span>在线考试</span>
        </el-menu-item>
        <el-menu-item index="/dashboard/stats">
          <el-icon><DataAnalysis /></el-icon>
          <span>成绩分析</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="background: #fff; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center;">
        <span style="font-weight: bold;">{{ currentPage }}</span>
        <div>
          <span>欢迎，{{ user?.username }}</span>
          <el-button type="text" @click="logout">退出</el-button>
        </div>
      </el-header>
      <el-main class="main-bg">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()
const user = ref(null)

const activeMenu = computed(() => route.path)

const currentPage = computed(() => {
  const map = {
    '/dashboard': '首页',
    '/dashboard/questions': '题库管理',
    '/dashboard/papers': '试卷管理',
    '/dashboard/papers/create': '创建试卷',
    '/dashboard/exams': '在线考试',
    '/dashboard/stats': '成绩分析'
  }
  return map[route.path] || '考试系统'
})

onMounted(() => {
  const userStr = localStorage.getItem('user')
  if (!userStr) {
    router.push('/')
    return
  }
  user.value = JSON.parse(userStr)
})

const logout = () => {
  localStorage.removeItem('user')
  router.push('/')
}
</script>

<style scoped>
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid #1f2d3d;
}
</style>
