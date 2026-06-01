<!-- 首页 -->
<view class="index-container">
  <!-- 用户信息栏 -->
  <view class="user-bar">
    <view class="user-info">
      <image class="avatar" src="/assets/default-avatar.png" mode="aspectFill" />
      <view class="info">
        <text class="username">{{ userInfo.username || '用户' }}</text>
        <text class="role">{{ userInfo.role_name || '员工' }}</text>
      </view>
    </view>
    <view class="logout-btn" @click="handleLogout">
      <text>退出</text>
    </view>
  </view>
  
  <!-- 消息通知 -->
  <view class="notice-bar" @click="goToNotifications">
    <image class="notice-icon" src="/assets/notice.png" mode="aspectFit" />
    <text class="notice-text">您有 {{ unreadCount }} 条未读消息</text>
    <text class="arrow">›</text>
  </view>
  
  <!-- 快捷功能 -->
  <view class="section-title">快捷功能</view>
  <view class="quick-actions">
    <view class="action-item" @click="goToMaterialQuery">
      <image class="action-icon" src="/assets/material.png" mode="aspectFit" />
      <text class="action-text">物资查询</text>
    </view>
    <view class="action-item" @click="goToInventory">
      <image class="action-icon" src="/assets/inventory.png" mode="aspectFit" />
      <text class="action-text">库存查看</text>
    </view>
    <view class="action-item" @click="goToRequest">
      <image class="action-icon" src="/assets/request.png" mode="aspectFit" />
      <text class="action-text">领料申请</text>
    </view>
    <view class="action-item" @click="goToReturn">
      <image class="action-icon" src="/assets/return.png" mode="aspectFit" />
      <text class="action-text">退料申请</text>
    </view>
    <view class="action-item" @click="goToApproval">
      <image class="action-icon" src="/assets/approval.png" mode="aspectFit" />
      <text class="action-text">审批进度</text>
    </view>
    <view class="action-item" @click="goToScanInbound">
      <image class="action-icon" src="/assets/scan.png" mode="aspectFit" />
      <text class="action-text">扫码入库</text>
    </view>
    <view class="action-item" @click="goToMyOrders">
      <image class="action-icon" src="/assets/order.png" mode="aspectFit" />
      <text class="action-text">我的单据</text>
    </view>
  </view>
  
  <!-- 待办事项 -->
  <view class="section-title">待办事项</view>
  <view class="todo-list">
    <view 
      class="todo-item" 
      v-for="item in pendingApprovals" 
      :key="item.id"
      @click="goToApprovalDetail(item)"
    >
      <view class="todo-content">
        <text class="todo-title">{{ item.title }}</text>
        <text class="todo-desc">{{ item.description }}</text>
      </view>
      <view class="todo-status">
        <text class="status-text">待审批</text>
      </view>
    </view>
    <view class="empty" v-if="pendingApprovals.length === 0">
      <text>暂无待办事项</text>
    </view>
  </view>
</view>
</template>

<script>
import { authAPI, notificationAPI, approvalAPI } from '../../utils/api'

export default {
  data() {
    return {
      userInfo: {},
      unreadCount: 0,
      pendingApprovals: []
    }
  },
  
  onShow() {
    this.loadUserInfo()
    this.loadUnreadCount()
    this.loadPendingApprovals()
  },
  
  methods: {
    // 加载用户信息
    loadUserInfo() {
      const user = wx.getStorageSync('wms_user') || {}
      this.userInfo = user
    },
    
    // 加载未读消息数
    async loadUnreadCount() {
      try {
        const count = await notificationAPI.getUnreadCount()
        this.unreadCount = count || 0
      } catch (e) {
        console.error(e)
      }
    },
    
    // 加载待审批列表
    async loadPendingApprovals() {
      try {
        const list = await approvalAPI.getPendingList()
        this.pendingApprovals = (list || []).slice(0, 5)
      } catch (e) {
        console.error(e)
      }
    },
    
    // 退出登录
    handleLogout() {
      wx.showModal({
        title: '提示',
        content: '确定要退出登录吗？',
        success: (res) => {
          if (res.confirm) {
            const app = getApp()
            app.logout()
          }
        }
      })
    },
    
    // 跳转页面
    goToMaterialQuery() {
      wx.switchTab({ url: '/pages/material-query/material-query' })
    },
    
    goToInventory() {
      wx.switchTab({ url: '/pages/inventory/inventory' })
    },
    
    goToRequest() {
      wx.navigateTo({ url: '/pages/request/request' })
    },
    
    goToReturn() {
      wx.navigateTo({ url: '/pages/return/return' })
    },
    
    goToApproval() {
      wx.switchTab({ url: '/pages/approval/approval' })
    },
    
    goToScanInbound() {
      wx.navigateTo({ url: '/pages/scan-inbound/scan-inbound' })
    },
    
    goToMyOrders() {
      wx.switchTab({ url: '/pages/my-orders/my-orders' })
    },
    
    goToNotifications() {
      wx.navigateTo({ url: '/pages/notifications/notifications' })
    },
    
    goToApprovalDetail(item) {
      wx.navigateTo({ 
        url: `/pages/approval-detail/approval-detail?id=${item.id}&type=${item.type}` 
      })
    }
  }
}
</script>

<style>
.index-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 20rpx;
}

.user-bar {
  background: linear-gradient(135deg, #1a237e 0%, #283593 100%);
  padding: 30rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
}

.avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 40rpx;
  background: #fff;
  margin-right: 20rpx;
}

.info {
  display: flex;
  flex-direction: column;
}

.username {
  font-size: 32rpx;
  color: #fff;
  font-weight: bold;
}

.role {
  font-size: 24rpx;
  color: rgba(255, 255, 255, 0.8);
  margin-top: 4rpx;
}

.logout-btn {
  padding: 10rpx 20rpx;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 8rpx;
}

.logout-btn text {
  font-size: 26rpx;
  color: #fff;
}

.notice-bar {
  background: #fff;
  padding: 24rpx 30rpx;
  display: flex;
  align-items: center;
  margin-bottom: 20rpx;
}

.notice-icon {
  width: 36rpx;
  height: 36rpx;
  margin-right: 16rpx;
}

.notice-text {
  flex: 1;
  font-size: 26rpx;
  color: #666;
}

.arrow {
  font-size: 32rpx;
  color: #999;
}

.section-title {
  font-size: 30rpx;
  font-weight: bold;
  color: #333;
  padding: 20rpx 30rpx;
}

.quick-actions {
  display: flex;
  flex-wrap: wrap;
  background: #fff;
  padding: 20rpx;
  margin: 0 20rpx;
  border-radius: 12rpx;
}

.action-item {
  width: 25%;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20rpx 0;
}

.action-icon {
  width: 64rpx;
  height: 64rpx;
  margin-bottom: 10rpx;
}

.action-text {
  font-size: 24rpx;
  color: #333;
}

.todo-list {
  margin: 0 20rpx;
  background: #fff;
  border-radius: 12rpx;
}

.todo-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24rpx 30rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.todo-item:last-child {
  border-bottom: none;
}

.todo-content {
  flex: 1;
}

.todo-title {
  font-size: 28rpx;
  color: #333;
  display: block;
}

.todo-desc {
  font-size: 24rpx;
  color: #999;
  margin-top: 8rpx;
  display: block;
}

.todo-status {
  padding: 8rpx 16rpx;
  background: #fff3e0;
  border-radius: 8rpx;
}

.status-text {
  font-size: 22rpx;
  color: #ff9800;
}

.empty {
  padding: 60rpx;
  text-align: center;
}

.empty text {
  font-size: 26rpx;
  color: #999;
}
</style>