<!-- 我的单据页面 -->
<view class="orders-container">
  <!-- 标签切换 -->
  <view class="tabs">
    <view 
      class="tab-item" 
      :class="{ active: currentTab === 'all' }"
      @click="switchTab('all')"
    >
      全部
    </view>
    <view 
      class="tab-item" 
      :class="{ active: currentTab === 'pending' }"
      @click="switchTab('pending')"
    >
      待审批
    </view>
    <view 
      class="tab-item" 
      :class="{ active: currentTab === 'approved' }"
      @click="switchTab('approved')"
    >
      已通过
    </view>
    <view 
      class="tab-item" 
      :class="{ active: currentTab === 'rejected' }"
      @click="switchTab('rejected')"
    >
      已驳回
    </view>
  </view>
  
  <!-- 订单列表 -->
  <scroll-view 
    class="orders-list" 
    scroll-y 
    @scrolltolower="loadMore"
    v-if="list.length > 0"
  >
    <view 
      class="order-item" 
      v-for="item in list" 
      :key="item.id"
      @click="goToDetail(item)"
    >
      <view class="item-header">
        <text class="order-no">{{ item.request_no || item.order_no }}</text>
        <text class="status-tag" :class="getStatusClass(item.status)">
          {{ getStatusName(item.status) }}
        </text>
      </view>
      <view class="item-content">
        <view class="content-row">
          <text class="label">类型：</text>
          <text class="value">{{ getTypeName(item.type) }}</text>
        </view>
        <view class="content-row">
          <text class="label">物料：</text>
          <text class="value">{{ item.material_name }}</text>
        </view>
        <view class="content-row" v-if="item.quantity">
          <text class="label">数量：</text>
          <text class="value">{{ item.quantity }}{{ item.unit }}</text>
        </view>
        <view class="content-row">
          <text class="label">申请时间：</text>
          <text class="value">{{ item.create_time || item.created_at }}</text>
        </view>
      </view>
      <view class="item-footer">
        <text class="footer-text" v-if="item.approval_comment">审批意见：{{ item.approval_comment }}</text>
      </view>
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
    <text class="empty-text">暂无单据记录</text>
  </view>
</view>
</template>

<script>
import { requestAPI, returnAPI } from '../../utils/api'
import { getStatusName, getStatusType } from '../../utils/util'

export default {
  data() {
    return {
      currentTab: 'all',
      list: [],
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
  },
  
  methods: {
    // 切换标签
    switchTab(tab) {
      this.currentTab = tab
      this.pagination.page = 1
      this.list = []
      this.hasMore = true
      this.loadData()
    },
    
    // 加载数据
    async loadData() {
      if (this.loading) return
      this.loading = true
      
      try {
        const params = {
          page: this.pagination.page,
          page_size: this.pagination.pageSize
        }
        
        let res
        
        if (this.currentTab === 'all') {
          res = await requestAPI.list(params)
        } else {
          res = await requestAPI.list({ ...params, status: this.currentTab })
        }
        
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
    
    // 加载更多
    loadMore() {
      if (!this.hasMore || this.loading) return
      this.pagination.page++
      this.loadData()
    },
    
    // 获取单据类型名称
    getTypeName(type) {
      const typeMap = {
        request: '领料申请',
        return: '退料申请',
        procurement: '采购申请',
        transfer: '调拨申请',
        scrap: '报废申请'
      }
      return typeMap[type] || '未知类型'
    },
    
    // 获取状态名称
    getStatusName(status) {
      return getStatusName(status, 'request')
    },
    
    // 获取状态样式
    getStatusClass(status) {
      const type = getStatusType(status)
      return {
        warning: type === 'warning',
        success: type === 'success',
        danger: type === 'danger',
        info: type === 'info'
      }
    },
    
    // 查看详情
    goToDetail(item) {
      const type = item.type || 'request'
      wx.navigateTo({
        url: `/pages/approval-detail/approval-detail?id=${item.id}&type=${type}`
      })
    }
  }
}
</script>

<style>
.orders-container {
  min-height: 100vh;
  background: #f5f5f5;
}

.tabs {
  display: flex;
  background: #fff;
  position: sticky;
  top: 0;
  z-index: 10;
}

.tab-item {
  flex: 1;
  text-align: center;
  padding: 24rpx 0;
  font-size: 28rpx;
  color: #666;
  position: relative;
}

.tab-item.active {
  color: #1a237e;
  font-weight: bold;
}

.tab-item.active::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 60rpx;
  height: 4rpx;
  background: #1a237e;
  border-radius: 2rpx;
}

.orders-list {
  height: calc(100vh - 100rpx);
  padding: 20rpx;
}

.order-item {
  background: #fff;
  border-radius: 12rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}

.order-no {
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
}

.status-tag {
  font-size: 22rpx;
  padding: 6rpx 12rpx;
  border-radius: 4rpx;
}

.status-tag.warning {
  background: #fff3e0;
  color: #ff9800;
}

.status-tag.success {
  background: #e8f5e9;
  color: #4caf50;
}

.status-tag.danger {
  background: #ffebee;
  color: #f44336;
}

.status-tag.info {
  background: #f5f5f5;
  color: #999;
}

.item-content {
  margin-bottom: 16rpx;
}

.content-row {
  display: flex;
  font-size: 26rpx;
  line-height: 1.8;
}

.content-row .label {
  color: #999;
  width: 120rpx;
}

.content-row .value {
  color: #666;
  flex: 1;
}

.item-footer {
  padding-top: 16rpx;
  border-top: 1rpx solid #f0f0f0;
}

.footer-text {
  font-size: 24rpx;
  color: #999;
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