<!-- 物资查询页面 -->
<view class="material-query-container">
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
      <image class="scan-icon" src="/assets/scan.png" mode="aspectFit" @click="handleScan" />
    </view>
    <button class="search-btn" @click="handleSearch">搜索</button>
  </view>
  
  <!-- 分类筛选 -->
  <view class="category-filter">
    <scroll-view class="category-scroll" scroll-x>
      <view 
        class="category-item" 
        :class="{ active: currentCategory === '' }"
        @click="selectCategory('')"
      >
        全部
      </view>
      <view 
        class="category-item" 
        v-for="cat in categories" 
        :key="cat.id"
        :class="{ active: currentCategory === cat.id }"
        @click="selectCategory(cat.id)"
      >
        {{ cat.name }}
      </view>
    </scroll-view>
  </view>
  
  <!-- 搜索结果列表 -->
  <scroll-view 
    class="result-list" 
    scroll-y 
    @scrolltolower="loadMore"
    v-if="list.length > 0"
  >
    <view 
      class="material-item" 
      v-for="item in list" 
      :key="item.id"
      @click="goToDetail(item)"
    >
      <view class="material-header">
        <text class="material-code">{{ item.material_code }}</text>
        <text class="material-name">{{ item.material_name }}</text>
      </view>
      <view class="material-info">
        <view class="info-row">
          <text class="label">规格型号：</text>
          <text class="value">{{ item.specification || '-' }}</text>
        </view>
        <view class="info-row">
          <text class="label">单位：</text>
          <text class="value">{{ item.unit }}</text>
        </view>
        <view class="info-row">
          <text class="label">单价：</text>
          <text class="value price">¥{{ item.unit_price?.toFixed(2) || '0.00' }}</text>
        </view>
      </view>
      <view class="material-actions">
        <button class="action-btn" @click.stop="checkInventory(item)">查看库存</button>
        <button class="action-btn primary" @click.stop="applyMaterial(item)">申请领用</button>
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
    <image class="empty-icon" src="/assets/empty.png" mode="aspectFit" />
    <text class="empty-text">暂无物料信息</text>
  </view>
  
  <!-- 初始状态 -->
  <view class="init-state" v-else-if="!searched">
    <text class="init-text">输入物料编码或名称进行搜索</text>
  </view>
</view>
</template>

<script>
import { materialAPI } from '../../utils/api'

export default {
  data() {
    return {
      keyword: '',
      currentCategory: '',
      categories: [],
      list: [],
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
  
  onLoad() {
    this.loadCategories()
  },
  
  methods: {
    // 加载分类
    async loadCategories() {
      try {
        const res = await materialAPI.getCategories()
        this.categories = res || []
      } catch (e) {
        console.error(e)
      }
    },
    
    // 搜索
    handleSearch() {
      if (!this.keyword && !this.currentCategory) {
        wx.showToast({ title: '请输入搜索条件', icon: 'none' })
        return
      }
      
      this.searched = true
      this.pagination.page = 1
      this.list = []
      this.hasMore = true
      this.loadData()
    },
    
    // 选择分类
    selectCategory(categoryId) {
      this.currentCategory = categoryId
      this.handleSearch()
    },
    
    // 加载数据
    async loadData() {
      if (this.loading) return
      this.loading = true
      
      try {
        const params = {
          page: this.pagination.page,
          page_size: this.pagination.pageSize,
          keyword: this.keyword,
          category_id: this.currentCategory
        }
        
        const res = await materialAPI.list(params)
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
    
    // 扫码
    handleScan() {
      wx.scanCode({
        success: (res) => {
          this.keyword = res.result
          this.handleSearch()
        }
      })
    },
    
    // 查看详情
    goToDetail(item) {
      wx.navigateTo({
        url: `/pages/material-detail/material-detail?id=${item.id}`
      })
    },
    
    // 查看库存
    checkInventory(item) {
      wx.navigateTo({
        url: `/pages/inventory/inventory?material_id=${item.id}`
      })
    },
    
    // 申请领用
    applyMaterial(item) {
      wx.navigateTo({
        url: `/pages/request/request?material_id=${item.id}&material_code=${item.material_code}`
      })
    }
  }
}
</script>

<style>
.material-query-container {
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
  display: flex;
  align-items: center;
  background: #f5f5f5;
  border-radius: 8rpx;
  padding: 0 20rpx;
  margin-right: 20rpx;
}

.search-input {
  flex: 1;
  height: 64rpx;
  font-size: 28rpx;
}

.scan-icon {
  width: 40rpx;
  height: 40rpx;
  margin-left: 16rpx;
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

.category-filter {
  background: #fff;
  padding: 16rpx 0;
  margin-bottom: 20rpx;
}

.category-scroll {
  white-space: nowrap;
  padding: 0 20rpx;
}

.category-item {
  display: inline-block;
  padding: 12rpx 24rpx;
  font-size: 26rpx;
  color: #666;
  background: #f5f5f5;
  border-radius: 32rpx;
  margin-right: 16rpx;
}

.category-item.active {
  background: #1a237e;
  color: #fff;
}

.result-list {
  height: calc(100vh - 280rpx);
  padding: 0 20rpx;
}

.material-item {
  background: #fff;
  border-radius: 12rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.material-header {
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

.material-info {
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

.info-row .price {
  color: #f44336;
  font-weight: bold;
}

.material-actions {
  display: flex;
  justify-content: flex-end;
}

.action-btn {
  font-size: 24rpx;
  padding: 12rpx 24rpx;
  margin-left: 16rpx;
  border-radius: 32rpx;
  background: #f5f5f5;
  color: #666;
  line-height: 1;
}

.action-btn.primary {
  background: #1a237e;
  color: #fff;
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

.empty,
.init-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx 0;
}

.empty-icon {
  width: 200rpx;
  height: 200rpx;
  margin-bottom: 20rpx;
}

.empty-text,
.init-text {
  font-size: 28rpx;
  color: #999;
}
</style>