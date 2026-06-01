<!-- 库存查看页面 -->
<view class="inventory-container">
  <!-- 搜索栏 -->
  <view class="search-bar">
    <view class="search-input-wrap">
      <input 
        class="search-input" 
        v-model="keyword" 
        placeholder="请输入物料编码或名称" 
        confirm-type="search"
        @confirm="handleSearch"
      />
    </view>
    <button class="search-btn" @click="handleSearch">搜索</button>
  </view>
  
  <!-- 库存汇总 -->
  <view class="summary-card" v-if="summary">
    <view class="summary-item">
      <text class="summary-value">{{ summary.total_items || 0 }}</text>
      <text class="summary-label">物料种类</text>
    </view>
    <view class="summary-item">
      <text class="summary-value">{{ summary.total_quantity || 0 }}</text>
      <text class="summary-label">总库存</text>
    </view>
    <view class="summary-item">
      <text class="summary-value warning">{{ summary.low_stock_count || 0 }}</text>
      <text class="summary-label">库存预警</text>
    </view>
  </view>
  
  <!-- 库存列表 -->
  <scroll-view 
    class="inventory-list" 
    scroll-y 
    @scrolltolower="loadMore"
    v-if="list.length > 0"
  >
    <view 
      class="inventory-item" 
      v-for="item in list" 
      :key="item.id"
      @click="goToDetail(item)"
    >
      <view class="item-header">
        <text class="material-code">{{ item.material_code }}</text>
        <text class="material-name">{{ item.material_name }}</text>
      </view>
      <view class="item-info">
        <view class="info-row">
          <text class="label">仓库：</text>
          <text class="value">{{ item.warehouse_name }}</text>
        </view>
        <view class="info-row">
          <text class="label">库区：</text>
          <text class="value">{{ item.area_name || '-' }}</text>
        </view>
        <view class="info-row">
          <text class="label">规格：</text>
          <text class="value">{{ item.specification || '-' }}</text>
        </view>
      </view>
      <view class="item-stock">
        <view class="stock-item">
          <text class="stock-value" :class="{ warning: item.quantity < item.safety_stock }">
            {{ item.quantity }}
          </text>
          <text class="stock-label">库存数量</text>
        </view>
        <view class="stock-item">
          <text class="stock-value">{{ item.available_quantity || item.quantity }}</text>
          <text class="stock-label">可用数量</text>
        </view>
        <view class="stock-item">
          <text class="stock-value">{{ item.safety_stock }}</text>
          <text class="stock-label">安全库存</text>
        </view>
      </view>
      <view class="item-status">
        <text 
          class="status-tag" 
          :class="item.quantity < item.safety_stock ? 'danger' : 'success'"
        >
          {{ item.quantity < item.safety_stock ? '库存不足' : '库存充足' }}
        </text>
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
  <view class="empty" v-else-if="!loading && searched">
    <text class="empty-text">暂无库存信息</text>
  </view>
</view>
</template>

<script>
import { inventoryAPI } from '../../utils/api'

export default {
  data() {
    return {
      keyword: '',
      list: [],
      summary: null,
      loading: false,
      searched: false,
      pagination: {
        page: 1,
        pageSize: 20,
        total: 0
      },
      hasMore: true
    }
  },
  
  onLoad(options) {
    if (options.material_id) {
      this.keyword = ''
      this.loadData()
    }
    this.loadSummary()
  },
  
  methods: {
    // 加载汇总
    async loadSummary() {
      try {
        const res = await inventoryAPI.getSummary()
        this.summary = res
      } catch (e) {
        console.error(e)
      }
    },
    
    // 搜索
    handleSearch() {
      this.searched = true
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
          page_size: this.pagination.pageSize,
          keyword: this.keyword
        }
        
        const res = await inventoryAPI.query(params)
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
    
    // 查看详情
    goToDetail(item) {
      wx.navigateTo({
        url: `/pages/inventory-detail/inventory-detail?id=${item.id}`
      })
    }
  }
}
</script>

<style>
.inventory-container {
  min-height: 100vh;
  background: #f5f5f5;
}

.search-bar {
  background: #fff;
  padding: 20rpx;
  display: flex;
  align-items: center;
}

.search-input-wrap {
  flex: 1;
  background: #f5f5f5;
  border-radius: 8rpx;
  padding: 0 20rpx;
  margin-right: 20rpx;
}

.search-input {
  height: 64rpx;
  font-size: 28rpx;
}

.search-btn {
  width: 120rpx;
  height: 64rpx;
  background: #1a237e;
  color: #fff;
  font-size: 28rpx;
  border-radius: 8rpx;
  line-height: 64rpx;
}

.summary-card {
  display: flex;
  background: #fff;
  padding: 30rpx 20rpx;
  margin: 20rpx;
  border-radius: 12rpx;
}

.summary-item {
  flex: 1;
  text-align: center;
}

.summary-value {
  display: block;
  font-size: 40rpx;
  font-weight: bold;
  color: #1a237e;
}

.summary-value.warning {
  color: #f44336;
}

.summary-label {
  font-size: 24rpx;
  color: #999;
  margin-top: 8rpx;
  display: block;
}

.inventory-list {
  height: calc(100vh - 340rpx);
  padding: 0 20rpx;
}

.inventory-item {
  background: #fff;
  border-radius: 12rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.item-header {
  margin-bottom: 16rpx;
}

.material-code {
  font-size: 24rpx;
  color: #1a237e;
  background: #e8eaf6;
  padding: 4rpx 12rpx;
  border-radius: 4rpx;
  margin-right: 12rpx;
}

.material-name {
  font-size: 30rpx;
  font-weight: bold;
  color: #333;
}

.item-info {
  margin-bottom: 16rpx;
}

.info-row {
  display: flex;
  font-size: 26rpx;
  line-height: 1.8;
}

.info-row .label {
  color: #999;
}

.info-row .value {
  color: #666;
}

.item-stock {
  display: flex;
  background: #f5f5f5;
  border-radius: 8rpx;
  padding: 20rpx;
  margin-bottom: 16rpx;
}

.stock-item {
  flex: 1;
  text-align: center;
}

.stock-value {
  display: block;
  font-size: 36rpx;
  font-weight: bold;
  color: #333;
}

.stock-value.warning {
  color: #f44336;
}

.stock-label {
  font-size: 22rpx;
  color: #999;
  margin-top: 4rpx;
  display: block;
}

.status-tag {
  display: inline-block;
  padding: 8rpx 16rpx;
  font-size: 22rpx;
  border-radius: 4rpx;
}

.status-tag.success {
  background: #e8f5e9;
  color: #4caf50;
}

.status-tag.danger {
  background: #ffebee;
  color: #f44336;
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