<!-- 扫码历史列表 -->
<view class="history-container">
  <view class="filter-bar">
    <picker mode="selector" :range="statusOptions" range-key="label" @change="handleStatusChange">
      <view class="filter-picker">{{ statusOptions.find(s => s.value === filterStatus)?.label || '全部状态' }}</view>
    </picker>
  </view>

  <view class="list">
    <view class="list-item" v-for="s in sessions" :key="s.id" @click="viewDetail(s)">
      <view class="item-header">
        <text class="session-no">{{ s.session_no }}</text>
        <text class="status-tag" :class="s.status">{{ s.status_name }}</text>
      </view>
      <view class="item-info">
        <text class="info-text">仓库: {{ s.warehouse_name }}</text>
        <text class="info-text">物资: {{ s.total_items }} 件</text>
      </view>
      <view class="item-time">{{ s.created_at?.substring(0, 19) || '' }}</view>
    </view>
    <view class="empty" v-if="!sessions.length">
      <text>暂无扫码记录</text>
    </view>
  </view>

  <view class="load-more" v-if="hasMore">
    <button class="load-btn" @click="loadMore" :disabled="loading">加载更多</button>
  </view>
</view>

<script>
import { scanInboundAPI } from '../../utils/api'

export default {
  data() {
    return {
      sessions: [],
      page: 1,
      pageSize: 20,
      hasMore: true,
      loading: false,
      filterStatus: '',
      statusOptions: [
        { value: '', label: '全部状态' },
        { value: 'active', label: '进行中' },
        { value: 'submitted', label: '已完成' },
      ],
    }
  },
  onLoad() {
    this.loadSessions()
  },
  methods: {
    async loadSessions() {
      this.loading = true
      try {
        const res = await scanInboundAPI.getSessionList({
          status: this.filterStatus || undefined,
          page: this.page,
          page_size: this.pageSize,
        })
        const items = res?.items || []
        this.sessions = this.page === 1 ? items : [...this.sessions, ...items]
        this.hasMore = items.length >= this.pageSize
      } catch (e) {
        console.error(e)
      } finally {
        this.loading = false
      }
    },
    loadMore() {
      if (!this.hasMore || this.loading) return
      this.page++
      this.loadSessions()
    },
    handleStatusChange(e) {
      const index = e.detail.value
      this.filterStatus = this.statusOptions[index]?.value || ''
      this.page = 1
      this.sessions = []
      this.loadSessions()
    },
    viewDetail(session) {
      wx.navigateTo({ url: `/pages/scan-detail/scan-detail?sessionId=${session.id}` })
    },
  },
}
</script>

<style>
.history-container {
  min-height: 100vh;
  background: #f5f5f5;
}
.filter-bar {
  background: #fff;
  padding: 20rpx;
  margin-bottom: 4rpx;
}
.filter-picker {
  font-size: 28rpx;
  color: #333;
  padding: 16rpx 20rpx;
  border: 2rpx solid #e0e0e0;
  border-radius: 12rpx;
}
.list-item {
  background: #fff;
  margin: 16rpx 20rpx;
  padding: 24rpx;
  border-radius: 16rpx;
}
.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12rpx;
}
.session-no {
  font-size: 30rpx;
  font-weight: bold;
  color: #1a237e;
}
.status-tag {
  font-size: 24rpx;
  padding: 4rpx 16rpx;
  border-radius: 20rpx;
}
.status-tag.active {
  background: #fff3e0;
  color: #e65100;
}
.status-tag.submitted {
  background: #e8f5e9;
  color: #2e7d32;
}
.item-info {
  display: flex;
  gap: 24rpx;
  margin-bottom: 8rpx;
}
.info-text {
  font-size: 26rpx;
  color: #666;
}
.item-time {
  font-size: 24rpx;
  color: #999;
}
.empty {
  text-align: center;
  padding: 60rpx;
  color: #999;
  font-size: 28rpx;
}
.load-more {
  text-align: center;
  padding: 20rpx;
}
.load-btn {
  font-size: 26rpx;
  color: #1a237e;
  background: #fff;
  border: 1rpx solid #1a237e;
  border-radius: 12rpx;
  padding: 8rpx 32rpx;
}
</style>
