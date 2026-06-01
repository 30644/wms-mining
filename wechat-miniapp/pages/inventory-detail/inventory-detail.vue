<!-- 库存详情页面 -->
<view class="detail-container">
  <!-- 库存概览 -->
  <view class="overview-section">
    <view class="overview-card">
      <view class="overview-title">当前库存</view>
      <view class="overview-value">{{ detail.quantity || 0 }}<text class="unit">{{ detail.unit }}</text></view>
    </view>
    <view class="overview-stats">
      <view class="stat-item">
        <text class="stat-label">仓库</text>
        <text class="stat-value">{{ detail.warehouse_name || '-' }}</text>
      </view>
      <view class="stat-item">
        <text class="stat-label">库位</text>
        <text class="stat-value">{{ detail.location_name || '-' }}</text>
      </view>
    </view>
  </view>
  
  <!-- 物料信息 -->
  <view class="section">
    <view class="section-title">物料信息</view>
    <view class="info-list">
      <view class="info-item">
        <text class="label">物料编码</text>
        <text class="value">{{ detail.material_code }}</text>
      </view>
      <view class="info-item">
        <text class="label">物料名称</text>
        <text class="value">{{ detail.material_name }}</text>
      </view>
      <view class="info-item">
        <text class="label">规格型号</text>
        <text class="value">{{ detail.specification || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">单位</text>
        <text class="value">{{ detail.unit || '-' }}</text>
      </view>
    </view>
  </view>
  
  <!-- 库存预警 -->
  <view class="section">
    <view class="section-title">库存预警</view>
    <view class="warning-list">
      <view class="warning-item" v-if="detail.is_low_stock">
        <view class="warning-icon low">!</view>
        <view class="warning-content">
          <text class="warning-title">库存不足</text>
          <text class="warning-desc">当前库存低于安全库存 ({{ detail.min_quantity }}{{ detail.unit }})</text>
        </view>
      </view>
      <view class="warning-item" v-if="detail.is_overstock">
        <view class="warning-icon high">!</view>
        <view class="warning-content">
          <text class="warning-title">库存过剩</text>
          <text class="warning-desc">当前库存超过最大库存 ({{ detail.max_quantity }}{{ detail.unit }})</text>
        </view>
      </view>
      <view class="warning-item" v-if="detail.is_expired">
        <view class="warning-icon danger">!</view>
        <view class="warning-content">
          <text class="warning-title">物料过期</text>
          <text class="warning-desc">物料已超过有效期</text>
        </view>
      </view>
      <view class="no-warning" v-if="!detail.is_low_stock && !detail.is_overstock && !detail.is_expired">
        <text>库存正常，无预警</text>
      </view>
    </view>
  </view>
  
  <!-- 库存限制 -->
  <view class="section">
    <view class="section-title">库存限制</view>
    <view class="info-list">
      <view class="info-item">
        <text class="label">安全库存</text>
        <text class="value">{{ detail.min_quantity || 0 }}{{ detail.unit }}</text>
      </view>
      <view class="info-item">
        <text class="label">最大库存</text>
        <text class="value">{{ detail.max_quantity || 0 }}{{ detail.unit }}</text>
      </view>
    </view>
  </view>
  
  <!-- 库存记录 -->
  <view class="section">
    <view class="section-title">库存记录</view>
    <view class="record-list" v-if="records.length > 0">
      <view 
        class="record-item" 
        v-for="item in records" 
        :key="item.id"
      >
        <view class="record-icon" :class="item.type">
          {{ item.type === 'in' ? '入' : '出' }}
        </view>
        <view class="record-content">
          <view class="record-header">
            <text class="record-type">{{ getRecordTypeName(item.type) }}</text>
            <text class="record-time">{{ item.create_time }}</text>
          </view>
          <view class="record-detail">
            <text>数量：{{ item.quantity }}{{ detail.unit }}</text>
            <text>单号：{{ item.order_no }}</text>
          </view>
        </view>
      </view>
      <view class="load-more" v-if="loading">
        <text>加载中...</text>
      </view>
      <view class="no-more" v-if="!hasMore && records.length > 0">
        <text>没有更多了</text>
      </view>
    </view>
    <view class="empty" v-else>
      <text>暂无库存记录</text>
    </view>
  </view>
  
  <!-- 操作按钮 -->
  <view class="action-bar">
    <button class="action-btn" @click="handleApply">申请领用</button>
    <button class="action-btn secondary" @click="handleReturn">申请退料</button>
  </view>
</view>
</template>

<script>
import { inventoryAPI } from '../../utils/api'

export default {
  data() {
    return {
      id: '',
      detail: {},
      records: [],
      loading: false,
      pagination: {
        page: 1,
        pageSize: 20
      },
      hasMore: true
    }
  },
  
  onLoad(options) {
    this.id = options.id || ''
    this.loadDetail()
    this.loadRecords()
  },
  
  onReachBottom() {
    this.loadMore()
  },
  
  methods: {
    // 加载详情
    async loadDetail() {
      wx.showLoading({ title: '加载中...' })
      
      try {
        const res = await inventoryAPI.getDetail(this.id)
        this.detail = res
      } catch (e) {
        console.error(e)
      } finally {
        wx.hideLoading()
      }
    },
    
    // 加载库存记录
    async loadRecords() {
      if (this.loading) return
      this.loading = true
      
      try {
        const params = {
          material_id: this.id,
          page: this.pagination.page,
          page_size: this.pagination.pageSize
        }
        
        const res = await inventoryAPI.getRecords(params)
        const newList = res?.list || []
        
        if (this.pagination.page === 1) {
          this.records = newList
        } else {
          this.records = [...this.records, ...newList]
        }
        
        this.hasMore = newList.length >= this.pagination.pageSize
        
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
      this.loadRecords()
    },
    
    // 获取记录类型名称
    getRecordTypeName(type) {
      const typeMap = {
        in: '入库',
        out: '出库',
        transfer: '调拨',
        check: '盘点',
        adjust: '调整'
      }
      return typeMap[type] || '未知'
    },
    
    // 申请领用
    handleApply() {
      wx.navigateTo({
        url: `/pages/request/request?material_id=${this.detail.material_id}&material_code=${this.detail.material_code}&material_name=${this.detail.material_name}`
      })
    },
    
    // 申请退料
    handleReturn() {
      wx.navigateTo({
        url: `/pages/return/return?material_id=${this.detail.material_id}&material_code=${this.detail.material_code}&material_name=${this.detail.material_name}`
      })
    }
  }
}
</script>

<style>
.detail-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 140rpx;
}

/* 概览 */
.overview-section {
  background: linear-gradient(135deg, #1a237e 0%, #3949ab 100%);
  padding: 40rpx 30rpx;
  color: #fff;
}

.overview-card {
  text-align: center;
  margin-bottom: 30rpx;
}

.overview-title {
  font-size: 26rpx;
  opacity: 0.8;
  margin-bottom: 10rpx;
}

.overview-value {
  font-size: 60rpx;
  font-weight: bold;
}

.overview-value .unit {
  font-size: 28rpx;
  margin-left: 10rpx;
}

.overview-stats {
  display: flex;
  justify-content: space-around;
}

.stat-item {
  text-align: center;
}

.stat-label {
  font-size: 24rpx;
  opacity: 0.7;
  display: block;
  margin-bottom: 8rpx;
}

.stat-value {
  font-size: 28rpx;
  font-weight: bold;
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

/* 预警信息 */
.warning-list {
  padding: 0 16rpx;
}

.warning-item {
  display: flex;
  align-items: flex-start;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.warning-item:last-child {
  border-bottom: none;
}

.warning-icon {
  width: 40rpx;
  height: 40rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
  font-weight: bold;
  color: #fff;
  margin-right: 16rpx;
  flex-shrink: 0;
}

.warning-icon.low {
  background: #ff9800;
}

.warning-icon.high {
  background: #2196f3;
}

.warning-icon.danger {
  background: #f44336;
}

.warning-content {
  flex: 1;
}

.warning-title {
  font-size: 26rpx;
  font-weight: bold;
  color: #333;
  display: block;
  margin-bottom: 8rpx;
}

.warning-desc {
  font-size: 24rpx;
  color: #999;
}

.no-warning {
  text-align: center;
  padding: 30rpx;
}

.no-warning text {
  font-size: 26rpx;
  color: #999;
}

/* 库存记录 */
.record-list {
  padding: 0 16rpx;
}

.record-item {
  display: flex;
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f0f0f0;
}

.record-item:last-child {
  border-bottom: none;
}

.record-icon {
  width: 60rpx;
  height: 60rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
  font-weight: bold;
  color: #fff;
  margin-right: 16rpx;
  flex-shrink: 0;
}

.record-icon.in {
  background: #4caf50;
}

.record-icon.out {
  background: #f44336;
}

.record-icon.transfer {
  background: #2196f3;
}

.record-content {
  flex: 1;
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8rpx;
}

.record-type {
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
}

.record-time {
  font-size: 22rpx;
  color: #999;
}

.record-detail {
  display: flex;
  flex-direction: column;
}

.record-detail text {
  font-size: 24rpx;
  color: #666;
  line-height: 1.6;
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
  text-align: center;
  padding: 60rpx;
}

.empty text {
  font-size: 26rpx;
  color: #999;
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
  background: #1a237e;
  color: #fff;
}

.action-btn.secondary {
  background: #e8eaf6;
  color: #1a237e;
  margin-left: 20rpx;
}
</style>