<!-- 消息通知页面 -->
<view class="notification-container">
  <!-- 标记已读按钮 -->
  <view class="action-bar" v-if="unreadCount > 0">
    <button class="mark-read-btn" @click="markAllAsRead">全部标记已读</button>
  </view>
  
  <!-- 通知列表 -->
  <scroll-view 
    class="notification-list" 
    scroll-y 
    @scrolltolower="loadMore"
    v-if="list.length > 0"
  >
    <view 
      class="notification-item" 
      :class="{ unread: !item.is_read }"
      v-for="item in list" 
      :key="item.id"
      @click="handleClick(item)"
    >
      <view class="item-icon">
        <image 
          :src="getIcon(item.type)" 
          mode="aspectFit" 
          class="icon"
        />
      </view>
      <view class="item-content">
        <view class="content-header">
          <text class="title">{{ item.title }}</text>
          <text class="time">{{ item.create_time }}</text>
        </view>
        <text class="content">{{ item.content }}</text>
      </view>
      <view class="unread-dot" v-if="!item.is_read"></view>
    </view>
    
    <view class="load-more" v-if="loading">
      <text>加载中...</text>
    </view>
    <view class="no-more" v-if="!hasMore && list.length > 0">
      <text>没有更多了</text>
    </view>
  </scroll-view>
  
  <!-- 空状态 -->
  <view class="empty" v-else-if="!loading">
    <text class="empty-text">暂无消息通知</text>
  </view>
</view>
</template>

<script>
import { notificationAPI } from '../../utils/api'

export default {
  data() {
    return {
      list: [],
      unreadCount: 0,
      loading: false,
      pagination: {
        page: 1,
        pageSize: 20,
        total: 0
      },
      hasMore: true
    }
  },
  
  onShow() {
    this.loadData()
    this.loadUnreadCount()
  },
  
  methods: {
    // 加载数据
    async loadData() {
      if (this.loading) return
      this.loading = true
      
      try {
        const params = {
          page: this.pagination.page,
          page_size: this.pagination.pageSize
        }
        
        const res = await notificationAPI.getList(params)
        const newList = res?.list || []
        
        if (this.pagination.page === 1) {
          this.list = newList
        } else {
          this.list = [...this.list, ...newList]
        }
        
        this.pagination.total = res?.total || 0
        this.hasMore = this.list.length < this.pagination.total
        
      } catch (e) {
        console.error(e)
      } finally {
        this.loading = false
      }
    },
    
    // 加载未读数
    async loadUnreadCount() {
      try {
        this.unreadCount = await notificationAPI.getUnreadCount()
      } catch (e) {
        console.error(e)
      }
    },
    
    // 加载更多
    loadMore() {
      if (!this.hasMore || this.loading) return
      this.pagination.page++
      this.loadData()
    },
    
    // 获取图标
    getIcon(type) {
      const iconMap = {
        approval: '/assets/approval.png',
        request: '/assets/request.png',
        inventory: '/assets/inventory.png',
        system: '/assets/system.png'
      }
      return iconMap[type] || '/assets/notice.png'
    },
    
    // 点击通知
    async handleClick(item) {
      // 标记已读
      if (!item.is_read) {
        try {
          await notificationAPI.markAsRead(item.id)
          item.is_read = true
          this.unreadCount = Math.max(0, this.unreadCount - 1)
        } catch (e) {
          console.error(e)
        }
      }
      
      // 跳转详情
      if (item.action_url) {
        wx.navigateTo({ url: item.action_url })
      }
    },
    
    // 全部标记已读
    async markAllAsRead() {
      wx.showLoading({ title: '处理中...' })
      
      try {
        await notificationAPI.markAllAsRead()
        wx.showToast({ title: '已全部标记已读', icon: 'success' })
        this.list.forEach(item => { item.is_read = true })
        this.unreadCount = 0
      } catch (e) {
        console.error(e)
      } finally {
        wx.hideLoading()
      }
    }
  }
}
</script>

<style>
.notification-container {
  min-height: 100vh;
  background: #f5f5f5;
}

.action-bar {
  background: #fff;
  padding: 20rpx;
  text-align: right;
}

.mark-read-btn {
  display: inline-block;
  font-size: 24rpx;
  color: #1a237e;
  background: #e8eaf6;
  padding: 12rpx 24rpx;
  border-radius: 32rpx;
}

.notification-list {
  height: calc(100vh - 80rpx);
  padding: 20rpx;
}

.notification-item {
  display: flex;
  background: #fff;
  border-radius: 12rpx;
  padding: 24rpx;
  margin-bottom: 16rpx;
  position: relative;
}

.notification-item.unread {
  background: #e8eaf6;
}

.item-icon {
  margin-right: 20rpx;
}

.icon {
  width: 64rpx;
  height: 64rpx;
}

.item-content {
  flex: 1;
}

.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8rpx;
}

.title {
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
}

.time {
  font-size: 22rpx;
  color: #999;
}

.content {
  font-size: 26rpx;
  color: #666;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.unread-dot {
  position: absolute;
  top: 24rpx;
  right: 24rpx;
  width: 16rpx;
  height: 16rpx;
  background: #f44336;
  border-radius: 50%;
}

.load-more,
.no-more {
  text-align: center;
  padding: 30rpx;
}

.load-more text,
.no-more text {
  font-size: 24rpx;
  color: #999;
}

.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx 0;
}

.empty-text {
  font-size: 28rpx;
  color: #999;
}
</style>