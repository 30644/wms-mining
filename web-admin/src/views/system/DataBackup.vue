<template>
  <div class="data-backup">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>数据备份</span>
          <el-button type="primary" @click="handleBackup" :loading="backingUp">立即备份</el-button>
        </div>
      </template>

      <el-table :data="backupList" v-loading="loading" border stripe empty-text="暂无备份记录">
        <el-table-column type="index" label="序号" width="55" />
        <el-table-column prop="filename" label="文件名" min-width="240" show-overflow-tooltip />
        <el-table-column label="大小" width="110">
          <template #default="{ row }">{{ formatSize(row.size) }}</template>
        </el-table-column>
        <el-table-column prop="modified_at" label="修改时间" width="180" />
        <el-table-column label="操作" width="160" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDownload(row)">下载</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { backupAPI } from '@/api/services'

export default {
  name: 'DataBackup',
  setup() {
    const loading = ref(false)
    const backingUp = ref(false)
    const backupList = ref([])

    const formatSize = (bytes) => {
      if (!bytes) return '0 B'
      if (bytes < 1024) return bytes + ' B'
      if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB'
      return (bytes / 1048576).toFixed(1) + ' MB'
    }

    const loadList = async () => {
      loading.value = true
      try {
        const res = await backupAPI.list()
        backupList.value = res.data.list || []
      } catch (e) {
        ElMessage.error('加载备份列表失败')
      } finally {
        loading.value = false
      }
    }

    const handleBackup = async () => {
      backingUp.value = true
      try {
        const res = await backupAPI.create()
        ElMessage.success(res.message || '备份成功')
        loadList()
      } catch (e) {
        ElMessage.error(e?.message || '备份失败')
      } finally {
        backingUp.value = false
      }
    }

    const handleDownload = async (row) => {
      try {
        const res = await backupAPI.download(row.filename)
        const blob = new Blob([res], { type: 'application/octet-stream' })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = row.filename
        link.click()
        window.URL.revokeObjectURL(url)
      } catch (e) {
        ElMessage.error('下载失败')
      }
    }

    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm(`确定删除备份「${row.filename}」吗？`, '提示', { type: 'warning' })
        await backupAPI.delete(row.filename)
        ElMessage.success('已删除')
        loadList()
      } catch (e) {
        if (e !== 'cancel') ElMessage.error(e?.message || '删除失败')
      }
    }

    onMounted(() => loadList())

    return { loading, backingUp, backupList, formatSize, handleBackup, handleDownload, handleDelete }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
