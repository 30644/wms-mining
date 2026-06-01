<!-- 审批进度页面 -->
<view class="approval-container">
  <!-- 标签切换 -->
  <view class="tabs">
    <view 
      class="tab-item" 
      :class="{ active: currentTab === 'pending' }"
      @click="switchTab('pending')"
    >
      待审批
      <view class="badge" v-if="pendingCount > 0">{{ pendingCount }}</view>
    </view>
    <view 
      class="tab-item" 
      :class="{ active: currentTab === 'approved' }"
      @click="switchTab('approved')"
    >
      已审批
    </view>
    <view 
      class="tab-item" 
      :class="{ active: currentTab === 'my' }"
      @click="switchTab('my')"
    >
      我的申请
    </view>
  </view>
  
  <!-- 审批列表 -->
  <scroll-view 
    class="approval-list" 
    scroll-y 
    @scrolltolower="loadMore"
    v-if="list.length > 0"
  >
    <view 
      class="approval-item" 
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
          <text class="label">申请人：</text>
          <text class="value">{{ item.applicant_name || item.creator_name }}</text>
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
      <view class="item-actions" v-if="currentTab === 'pending'">
        <button class="action-btn approve" @click.stop="handleApprove(item)">批准</button>
        <button class="action-btn reject" @click.stop="handleReject(item)">驳回</button>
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
    <text class="empty-text">暂无审批记录</text>
  </view>
  
  <!-- 驳回弹窗 -->
  <view class="reject-modal" v-if="showRejectModal">
    <view class="modal-mask" @click="showRejectModal = false"></view>
    <view class="modal-content">
      <view class="modal-title">驳回原因</view>
      <textarea 
        class="modal-textarea" 
        v-model="rejectReason" 
        placeholder="请输入驳回原因"
        maxlength="200"
      />
      <view class="modal-actions">
        <button class="modal-btn cancel" @click="showRejectModal = false">取消</button>
        <button class="modal-btn confirm" @click="confirmReject">确定</button>
      </view>
    </view>
  </view>
</view>
</template>

<script>
import { approvalAPI, requestAPI } from '../../utils/api'
import { getStatusName, getStatusType } from '../../utils/util'

export default {
  data() {
    return {
      currentTab: 'pending',
      list: [],
      pendingCount: 0,
      loading: false,
      pagination: {
        page: 1,
        pageSize: 20,
        total: 0
      },
      hasMore: true,
      showRejectModal: false,
      rejectReason: '',
      currentItem: null
    }
  },
  
  onShow() {
    this.loadData()
    this.loadPendingCount()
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
    
    // 加载待审批数量
    async loadPendingCount() {
      try {
        const res = await approvalAPI.getPendingList()
        this.pendingCount = res?.length || 0
      } catch (e) {
        console.error(e)
      }
    },
    
    // 加载数据
    async loadData() {
      if (this.loading) return
      this.loading = true
      
      try {
        let res
        const params = {
          page: this.pagination.page,
          page_size: this.pagination.pageSize
        }
        
        if (this.currentTab === 'pending') {
          res = await approvalAPI.getPendingList()
          const newList = (res || []).slice(
            (this.pagination.page - 1) * this.pagination.pageSize,
            this.pagination.page * this.pagination.pageSize
          )
          if (this.pagination.page === 1) {
            this.list = newList
          } else {
            this.list = [...this.list, ...newList]
          }
        } else if (this.currentTab === 'approved') {
          res = await approvalAPI.getMyApprovals({ ...params, status: 'approved' })
          this.list = res?.list || []
        } else {
          res = await requestAPI.list(params)
          this.list = res?.list || []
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
      wx.navigateTo({
        url: `/pages/approval-detail/approval-detail?id=${item.id}&type=${item.type || 'request'}`
      })
    },
    
    // 批准
    handleApprove(item) {
      wx.showModal({
        title: '确认批准',
        content: '确定要批准此申请吗？',
        success: async (res) => {
          if (res.confirm) {
            try {
              await approvalAPI.approve(item.id, { comment: '' })
              wx.showToast({ title: '批准成功', icon: 'success' })
              this.loadData()
              this.loadPendingCount()
            } catch (e) {
              console.error(e)
            }
          }
        }
      })
    },
    
    // 驳回
    handleReject(item) {
      this.currentItem = item
      this.rejectReason = ''
      this.showRejectModal = true
    },
    
    // 确认驳回
    async confirmReject() {
      if (!this.rejectReason.trim()) {
        wx.showToast({ title: '请输入驳回原因', icon: 'none' })
        return
      }
      
      try {
        await approvalAPI.reject(this.currentItem.id, { 
          comment: this.rejectReason 
        })
        wx.showToast({ title: '驳回成功', icon: 'success' })
        this.showRejectModal = false
        this.loadData()
        this.loadPendingCount()
      } catch (e) {
        console.error(e)
      }
    }
  }
}
</script>

<style>
.approval-container {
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

.badge {
  position: absolute;
  top: 16rpx;
  right: 20%;
  min-width: 32rpx;
  height: 32rpx;
  background: #f44336;
  color: #fff;
  font-size: 20rpx;
  border-radius: 16rpx;
  text-align: center;
  line-height: 32rpx;
  padding: 0 8rpx;
}

.approval-list {
  height: calc(100vh - 100rpx);
  padding: 20rpx;
}

.approval-item {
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
  width: 140rpx;
}

.content-row .value {
  color: #666;
  flex: 1;
}

.item-actions {
  display: flex;
  justify-content: flex-end;
}

.action-btn {
  font-size: 24rpx;
  padding: 12rpx 32rpx;
  border-radius: 32rpx;
  margin-left: 16rpx;
  line-height: 1;
}

.action-btn.approve {
  background: #1a237e;
  color: #fff;
}

.action-btn.reject {
  background: #f5f5f5;
  color: #666;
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

/* 驳回弹窗 */
.reject-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 100;
}

.modal-mask {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
}

.modal-content {
  position: absolute;
  left: 40rpx;
  right: 40rpx;
  top: 50%;
  transform: translateY(-50%);
  background: #fff;
  border-radius: 16rpx;
  padding: 30rpx;
}

.modal-title {
  font-size: 32rpx;
  font-weight: bold;
  color: #333;
  margin-bottom: 20rpx;
  text-align: center;
}

.modal-textarea {
  width: 100%;
  height: 200rpx;
  border: 2rpx solid #e0e0e0;
  border-radius: 8rpx;
  padding: 20rpx;
  font-size: 28rpx;
  box-sizing: border-box;
}

.modal-actions {
  display: flex;
  margin-top: 30rpx;
}

.modal-btn {
  flex: 1;
  height: 72rpx;
  font-size: 28rpx;
  border-radius: 36rpx;
  line-height: 72rpx;
}

.modal-btn.cancel {
  background: #f5f5f5;
  color: #666;
  margin-right: 20rpx;
}

.modal-btn.confirm {
  background: #1a237e;
  color: #fff;
}
</style>