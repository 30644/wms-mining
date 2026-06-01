<!-- 物料详情页面 -->
<view class="detail-container">
  <!-- 基本信息 -->
  <view class="section">
    <view class="section-title">基本信息</view>
    <view class="info-list">
      <view class="info-item">
        <text class="label">物料编码</text>
        <text class="value">{{ detail.code }}</text>
      </view>
      <view class="info-item">
        <text class="label">物料名称</text>
        <text class="value">{{ detail.name }}</text>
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
        <text class="label">物料分类</text>
        <text class="value">{{ detail.category_name || '-' }}</text>
      </view>
    </view>
  </view>
  
  <!-- 库存信息 -->
  <view class="section" v-if="detail.inventory">
    <view class="section-title">库存信息</view>
    <view class="info-list">
      <view class="info-item">
        <text class="label">当前库存</text>
        <text class="value highlight">{{ detail.inventory.quantity }}{{ detail.unit }}</text>
      </view>
      <view class="info-item">
        <text class="label">仓库</text>
        <text class="value">{{ detail.inventory.warehouse_name || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">库位</text>
        <text class="value">{{ detail.inventory.location_name || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">库存状态</text>
        <text class="value status" :class="getInventoryStatusClass(detail.inventory)">
          {{ getInventoryStatus(detail.inventory) }}
        </text>
      </view>
    </view>
  </view>
  
  <!-- 库存预警 -->
  <view class="section" v-if="detail.inventory">
    <view class="section-title">库存预警</view>
    <view class="warning-list">
      <view class="warning-item" v-if="detail.inventory.is_low_stock">
        <view class="warning-icon low">!</view>
        <text class="warning-text">库存低于安全库存 ({{ detail.inventory.min_quantity }}{{ detail.unit }})</text>
      </view>
      <view class="warning-item" v-if="detail.inventory.is_overstock">
        <view class="warning-icon high">!</view>
        <text class="warning-text">库存超过最大库存 ({{ detail.inventory.max_quantity }}{{ detail.unit }})</text>
      </view>
      <view class="warning-item" v-if="detail.inventory.is_expired">
        <view class="warning-icon danger">!</view>
        <text class="warning-text">物料已过期</text>
      </view>
      <view class="no-warning" v-if="!detail.inventory.is_low_stock && !detail.inventory.is_overstock && !detail.inventory.is_expired">
        <text>库存正常，无预警</text>
      </view>
    </view>
  </view>
  
  <!-- 其他信息 -->
  <view class="section">
    <view class="section-title">其他信息</view>
    <view class="info-list">
      <view class="info-item">
        <text class="label">创建时间</text>
        <text class="value">{{ detail.create_time || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">更新时间</text>
        <text class="value">{{ detail.update_time || '-' }}</text>
      </view>
      <view class="info-item">
        <text class="label">备注</text>
        <text class="value">{{ detail.remark || '-' }}</text>
      </view>
    </view>
  </view>
  
  <!-- 操作按钮 -->
  <view class="action-bar">
    <button class="action-btn" @click="handleApply">申请领用</button>
    <button class="action-btn secondary" @click="handleViewInventory">查看库存</button>
  </view>
</view>
</template>

<script>
import { materialAPI } from '../../utils/api'

export default {
  data() {
    return {
      id: '',
      detail: {}
    }
  },
  
  onLoad(options) {
    this.id = options.id || ''
    this.loadDetail()
  },
  
  methods: {
    // 加载详情
    async loadDetail() {
      wx.showLoading({ title: '加载中...' })
      
      try {
        const res = await materialAPI.getDetail(this.id)
        this.detail = res
      } catch (e) {
        console.error(e)
      } finally {
        wx.hideLoading()
      }
    },
    
    // 获取库存状态
    getInventoryStatus(inventory) {
      if (!inventory) return '-'
      if (inventory.is_expired) return '已过期'
      if (inventory.is_low_stock) return '库存不足'
      if (inventory.is_overstock) return '库存过剩'
      return '正常'
    },
    
    // 获取库存状态样式
    getInventoryStatusClass(inventory) {
      if (!inventory) return ''
      if (inventory.is_expired || inventory.is_low_stock) return 'danger'
      if (inventory.is_overstock) return 'warning'
      return 'success'
    },
    
    // 申请领用
    handleApply() {
      wx.navigateTo({
        url: `/pages/request/request?material_id=${this.id}&material_code=${this.detail.code}&material_name=${this.detail.name}`
      })
    },
    
    // 查看库存
    handleViewInventory() {
      wx.navigateTo({
        url: `/pages/inventory-detail/inventory-detail?id=${this.id}`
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

.info-item .value.highlight {
  font-size: 32rpx;
  font-weight: bold;
  color: #1a237e;
}

.info-item .value.status {
  font-weight: bold;
}

.info-item .value.status.success {
  color: #4caf50;
}

.info-item .value.status.warning {
  color: #ff9800;
}

.info-item .value.status.danger {
  color: #f44336;
}

/* 预警信息 */
.warning-list {
  padding: 0 16rpx;
}

.warning-item {
  display: flex;
  align-items: center;
  padding: 16rpx 0;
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

.warning-text {
  font-size: 26rpx;
  color: #666;
}

.no-warning {
  text-align: center;
  padding: 30rpx;
}

.no-warning text {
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