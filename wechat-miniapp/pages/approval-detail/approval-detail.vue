<!-- 审批详情页面 -->
<view class="detail-container">
  <!-- 基本信息 -->
  <view class="section">
    <view class="section-title">基本信息</view>
    <view class="info-list">
      <view class="info-item">
        <text class="label">单据编号</text>
        <text class="value">{{ detail.request_no || detail.order_no || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">单据类型</text>
        <text class="value">{{ getTypeName(detail.type) }}</text>
      </view>
      <view class="info-item">
        <text class="label">申请人</text>
        <text class="value">{{ detail.applicant_name || detail.creator_name || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">申请时间</text>
        <text class="value">{{ detail.create_time || detail.created_at || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">当前状态</text>
        <text class="value status" :class="getStatusClass(detail.status)">
          {{ getStatusName(detail.status) }}
        </text>
      </view>
    </view>
  </view>
  
  <!-- 物料信息 -->
  <view class="section" v-if="detail.material_name">
    <view class="section-title">物料信息</view>
    <view class="info-list">
      <view class="info-item">
        <text class="label">物料名称</text>
        <text class="value">{{ detail.material_name }}</text>
      </view>
      <view class="info-item">
        <text class="label">物料编码</text>
        <text class="value">{{ detail.material_code }}</text>
      </view>
      <view class="info-item">
        <text class="label">规格型号</text>
        <text class="value">{{ detail.specification || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">单位</text>
        <text class="value">{{ detail.unit || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">申请数量</text>
        <text class="value">{{ detail.quantity }}</text>
      </view>
    </view>
  </view>
  
  <!-- 申请原因 -->
  <view class="section" v-if="detail.reason">
    <view class="section-title">申请原因</view>
    <view class="reason-content">{{ detail.reason }}</view>
  </view>
  
  <!-- 审批流程 -->
  <view class="section">
    <view class="section-title">审批流程</view>
    <view class="approval-flow">
      <view 
        class="flow-item" 
        v-for="(item, index) in approvalHistory" 
        :key="index"
        :class="{ current: index === approvalHistory.length - 1 && detail.status === 'pending' }"
      >
        <view class="flow-dot">
          <view class="dot" :class="getFlowDotClass(item.status)"></view>
          <view class="line" v-if="index < approvalHistory.length - 1"></view>
        </view>
        <view class="flow-content">
          <view class="flow-header">
            <text class="flow-title">{{ item.action_name || getActionName(item.action) }}</text>
            <text class="flow-time">{{ item.create_time }}</text>
          </view>
          <view class="flow-user">{{ item.operator_name }}</view>
          <view class="flow-comment" v-if="item.comment">{{ item.comment }}</view>
        </view>
      </view>
      
      <view class="flow-item" v-if="detail.status === 'pending'">
        <view class="flow-dot">
          <view class="dot pending"></view>
        </view>
        <view class="flow-content">
          <view class="flow-header">
            <text class="flow-title">待审批</text>
          </view>
        </view>
      </view>
    </view>
  </view>
  
  <!-- 审批操作 -->
  <view class="action-bar" v-if="canApprove && detail.status === 'pending'">
    <button class="action-btn reject" @click="showRejectModal = true">驳回</button>
    <button class="action-btn approve" @click="handleApprove">批准</button>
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
import { approvalAPI } from '../../utils/api'
import { getStatusName, getStatusType } from '../../utils/util'

export default {
  data() {
    return {
      id: '',
      type: 'request',
      detail: {},
      approvalHistory: [],
      canApprove: false,
      showRejectModal: false,
      rejectReason: ''
    }
  },
  
  onLoad(options) {
    this.id = options.id || ''
    this.type = options.type || 'request'
    this.loadDetail()
  },
  
  methods: {
    // 加载详情
    async loadDetail() {
      wx.showLoading({ title: '加载中...' })
      
      try {
        const res = await approvalAPI.getDetail(this.id)
        this.detail = res.detail || res
        this.approvalHistory = res.history || []
        this.canApprove = res.can_approve || false
      } catch (e) {
        console.error(e)
      } finally {
        wx.hideLoading()
      }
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
    
    // 获取操作名称
    getActionName(action) {
      const actionMap = {
        submit: '提交申请',
        approve: '审批通过',
        reject: '审批驳回'
      }
      return actionMap[action] || action
    },
    
    // 获取流程节点样式
    getFlowDotClass(status) {
      return {
        success: status === 'approved',
        danger: status === 'rejected',
        pending: status === 'pending'
      }
    },
    
    // 批准
    handleApprove() {
      wx.showModal({
        title: '确认批准',
        content: '确定要批准此申请吗？',
        success: async (res) => {
          if (res.confirm) {
            try {
              await approvalAPI.approve(this.id, { comment: '' })
              wx.showToast({ title: '批准成功', icon: 'success' })
              setTimeout(() => {
                wx.navigateBack()
              }, 1500)
            } catch (e) {
              console.error(e)
            }
          }
        }
      })
    },
    
    // 确认驳回
    async confirmReject() {
      if (!this.rejectReason.trim()) {
        wx.showToast({ title: '请输入驳回原因', icon: 'none' })
        return
      }
      
      try {
        await approvalAPI.reject(this.id, { 
          comment: this.rejectReason 
        })
        wx.showToast({ title: '驳回成功', icon: 'success' })
        this.showRejectModal = false
        setTimeout(() => {
          wx.navigateBack()
        }, 1500)
      } catch (e) {
        console.error(e)
      }
    }
  }
}
</script>

<style>
.detail-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 120rpx;
}

.section {
  background: #fff;
  margin-bottom: 20rpx;
  padding: 24rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: bold;
  color: #1a237e;
  margin-bottom: 20rpx;
  padding-left: 16rpx;
  border-left: 6rpx solid #1a237e;
}

.info-list {
  padding: 0 16rpx;
}

.info-item {
  display: flex;
  justify-content: space-between;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.info-item:last-child {
  border-bottom: none;
}

.info-item .label {
  font-size: 26rpx;
  color: #999;
}

.info-item .value {
  font-size: 26rpx;
  color: #333;
}

.info-item .value.status {
  font-weight: bold;
}

.info-item .value.status.warning {
  color: #ff9800;
}

.info-item .value.status.success {
  color: #4caf50;
}

.info-item .value.status.danger {
  color: #f44336;
}

.reason-content {
  font-size: 26rpx;
  color: #666;
  line-height: 1.8;
  padding: 0 16rpx;
}

/* 审批流程 */
.approval-flow {
  padding: 16rpx;
}

.flow-item {
  display: flex;
  position: relative;
}

.flow-item.current .flow-dot .dot {
  box-shadow: 0 0 0 4rpx rgba(26, 35, 126, 0.2);
}

.flow-dot {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-right: 20rpx;
}

.dot {
  width: 20rpx;
  height: 20rpx;
  border-radius: 50%;
  background: #e0e0e0;
}

.dot.success {
  background: #4caf50;
}

.dot.danger {
  background: #f44336;
}

.dot.pending {
  background: #ff9800;
}

.line {
  width: 2rpx;
  flex: 1;
  background: #e0e0e0;
  margin: 8rpx 0;
}

.flow-content {
  flex: 1;
  padding-bottom: 30rpx;
}

.flow-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8rpx;
}

.flow-title {
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
}

.flow-time {
  font-size: 22rpx;
  color: #999;
}

.flow-user {
  font-size: 24rpx;
  color: #666;
  margin-bottom: 8rpx;
}

.flow-comment {
  font-size: 24rpx;
  color: #999;
  background: #f5f5f5;
  padding: 12rpx;
  border-radius: 8rpx;
}

/* 操作栏 */
.action-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  background: #fff;
  padding: 20rpx 30rpx;
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));
  box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.1);
}

.action-btn {
  flex: 1;
  height: 80rpx;
  font-size: 28rpx;
  border-radius: 40rpx;
  line-height: 80rpx;
}

.action-btn.approve {
  background: #1a237e;
  color: #fff;
  margin-left: 20rpx;
}

.action-btn.reject {
  background: #f5f5f5;
  color: #666;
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