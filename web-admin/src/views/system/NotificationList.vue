<template>
  <div class="notification-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>站内通知</span>
          <div>
            <el-button @click="markAllRead" :disabled="!unreadCount">全部已读</el-button>
          </div>
        </div>
      </template>

      <el-tabs v-model="tab" @tab-change="loadData">
        <el-tab-pane label="全部" name="all" />
        <el-tab-pane :label="'未读 (' + unreadCount + ')'" name="unread" />
        <el-tab-pane label="已读" name="read" />
      </el-tabs>

      <el-table :data="list" v-loading="loading" border stripe empty-text="暂无通知">
        <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="content" label="内容" min-width="300" show-overflow-tooltip />
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_read ? 'info' : 'warning'" size="small" effect="plain" round>
              {{ row.is_read ? '已读' : '未读' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="170" />
        <el-table-column label="操作" width="80" align="center">
          <template #default="{ row }">
            <el-button v-if="!row.is_read" type="primary" link size="small" @click="markRead(row)">标为已读</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="page" v-model:page-size="pageSize"
          :total="total" :page-sizes="[10, 20, 50]" background small
          layout="total, sizes, prev, pager, next"
          @current-change="loadData" @size-change="loadData"
        />
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { notificationAPI } from '@/api/services'

export default {
  name: 'NotificationList',
  setup() {
    const loading = ref(false)
    const tab = ref('all')
    const list = ref([])
    const page = ref(1)
    const pageSize = ref(20)
    const total = ref(0)

    const unreadCount = ref(0)

    const fetchUnreadCount = async () => {
      try {
        const res = await notificationAPI.unreadCount()
        unreadCount.value = res.data?.count || 0
      } catch (e) { /* silent */ }
    }

    const loadData = async () => {
      loading.value = true
      try {
        const params = { page: page.value, page_size: pageSize.value }
        if (tab.value === 'unread') params.is_read = false
        else if (tab.value === 'read') params.is_read = true
        const res = await notificationAPI.list(params)
        list.value = res.data.list || []
        total.value = res.data.total || 0
      } catch (e) {
        ElMessage.error('加载通知失败')
      } finally {
        loading.value = false
      }
    }

    const markRead = async (row) => {
      try {
        await notificationAPI.markRead(row.id)
        row.is_read = true
        fetchUnreadCount()
        ElMessage.success('已标记为已读')
      } catch (e) {
        ElMessage.error('操作失败')
      }
    }

    const markAllRead = async () => {
      try {
        await notificationAPI.markAllRead()
        list.value.forEach(n => n.is_read = true)
        fetchUnreadCount()
        ElMessage.success('全部已读')
      } catch (e) {
        ElMessage.error('操作失败')
      }
    }

    onMounted(() => { loadData(); fetchUnreadCount() })

    return { loading, tab, list, page, pageSize, total, unreadCount,
             loadData, markRead, markAllRead }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
</style>
