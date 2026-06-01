<!-- 扫码会话详情 -->
<view class="detail-container">
  <view class="header-section">
    <view class="header-row">
      <text class="session-no">{{ session.session_no }}</text>
      <text class="status-tag" :class="session.status">{{ session.status_name }}</text>
    </view>
    <view class="info-row">
      <text class="label">仓库：</text>
      <text class="value">{{ session.warehouse_name }}</text>
    </view>
    <view class="info-row">
      <text class="label">操作人：</text>
      <text class="value">{{ session.operator_name }}</text>
    </view>
    <view class="info-row">
      <text class="label">创建时间：</text>
      <text class="value">{{ session.created_at?.substring(0, 19) || '' }}</text>
    </view>
  </view>

  <view class="section-title">入库明细 ({{ (session.orders || []).length }} 条)</view>

  <view class="order-list">
    <view class="order-item" v-for="(order, idx) in session.orders" :key="order.id">
      <view class="order-header">
        <text class="order-index">#{{ idx + 1 }}</text>
        <text class="order-no">{{ order.inbound_no }}</text>
        <text class="order-status">{{ order.status_name }}</text>
      </view>
      <view class="order-detail">
        <text>物资: {{ order.material_name }}</text>
        <text>库位: {{ order.location_code }}</text>
        <text>数量: {{ order.quantity }} | 类型: {{ order.inbound_type_name }}</text>
        <text v-if="order.supplier">供应商: {{ order.supplier }}</text>
      </view>
    </view>
    <view class="empty" v-if="!(session.orders || []).length">
      <text>暂无入库记录</text>
    </view>
  </view>
</view>

<script>
import { scanInboundAPI } from '../../utils/api'

export default {
  data() {
    return {
      session: {},
    }
  },
  onLoad(options) {
    if (options.sessionId) {
      this.loadDetail(options.sessionId)
    }
  },
  methods: {
    async loadDetail(sessionId) {
      wx.showLoading({ title: '加载中...' })
      try {
        const res = await scanInboundAPI.getSessionDetail(sessionId)
        this.session = res || {}
      } catch (e) {
        console.error(e)
        wx.showToast({ title: '加载失败', icon: 'none' })
      } finally {
        wx.hideLoading()
      }
    },
  },
}
</script>

<style>
.detail-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 40rpx;
}
.header-section {
  background: #fff;
  margin: 20rpx;
  padding: 24rpx;
  border-radius: 16rpx;
}
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}
.session-no {
  font-size: 32rpx;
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
.info-row {
  display: flex;
  margin-bottom: 8rpx;
}
.label {
  font-size: 26rpx;
  color: #999;
  width: 140rpx;
}
.value {
  font-size: 26rpx;
  color: #333;
}
.section-title {
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
  margin: 20rpx;
  padding-left: 10rpx;
  border-left: 6rpx solid #1a237e;
}
.order-item {
  background: #fff;
  margin: 12rpx 20rpx;
  padding: 20rpx;
  border-radius: 12rpx;
}
.order-header {
  display: flex;
  align-items: center;
  margin-bottom: 12rpx;
}
.order-index {
  font-size: 26rpx;
  color: #999;
  margin-right: 12rpx;
}
.order-no {
  font-size: 26rpx;
  color: #333;
  font-weight: bold;
  flex: 1;
}
.order-status {
  font-size: 24rpx;
  color: #1a237e;
}
.order-detail text {
  display: block;
  font-size: 24rpx;
  color: #666;
  margin-bottom: 4rpx;
}
.empty {
  text-align: center;
  padding: 60rpx;
  color: #999;
  font-size: 28rpx;
}
</style>
