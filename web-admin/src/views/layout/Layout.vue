<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="sidebar">
      <div class="logo">
        <img
          v-if="!isCollapse"
          src="@/assets/logo.png"
          alt="logo"
          class="logo-img"
          @error="handleImageError"
        />
        <span v-if="!isCollapse" class="logo-text">仓储管理</span>
        <span v-else class="logo-text-mini">WMS</span>
      </div>

      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        router
        class="sidebar-menu"
        background-color="#1a365d"
        text-color="#bfcbd9"
        active-text-color="#409eff"
      >
        <!-- 物料管理 -->
        <el-sub-menu index="/material">
          <template #title>
            <el-icon><Box /></el-icon>
            <span>物料管理</span>
          </template>
          <el-menu-item index="/material/list">物料列表</el-menu-item>
          <el-menu-item index="/material/category">物料分类</el-menu-item>
        </el-sub-menu>

        <!-- 仓库管理 -->
        <el-sub-menu index="/warehouse">
          <template #title>
            <el-icon><OfficeBuilding /></el-icon>
            <span>仓库管理</span>
          </template>
          <el-menu-item index="/warehouse/list">仓库列表</el-menu-item>
          <el-menu-item index="/warehouse/material-distribution">物料位置分布</el-menu-item>
        </el-sub-menu>

        <!-- 库存管理 -->
        <el-sub-menu index="/inventory">
          <template #title>
            <el-icon><Goods /></el-icon>
            <span>库存管理</span>
          </template>
          <el-menu-item index="/inventory/dashboard">现存量展示</el-menu-item>
          <el-menu-item index="/inventory/check">库存盘点</el-menu-item>
          <el-menu-item index="/inventory/alert">库存预警</el-menu-item>
          <el-menu-item index="/inventory/ledger">库存台账</el-menu-item>
        </el-sub-menu>

        <!-- 入库管理 -->
        <el-sub-menu index="/inbound">
          <template #title>
            <el-icon><Bottom /></el-icon>
            <span>入库管理</span>
          </template>
          <el-menu-item index="/inbound/list">入库单列表</el-menu-item>
          <el-menu-item index="/inbound/create">到货登记</el-menu-item>
          <el-menu-item index="/inbound/scan">扫码入库</el-menu-item>
        </el-sub-menu>

        <!-- 出库管理 -->
        <el-sub-menu index="/outbound">
          <template #title>
            <el-icon><Top /></el-icon>
            <span>出库管理</span>
          </template>
          <el-menu-item index="/outbound/list">出库单列表</el-menu-item>
          <el-menu-item index="/outbound/create">创建出库单</el-menu-item>
        </el-sub-menu>

        <!-- 需求申请 -->
        <el-sub-menu index="/request">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>需求申请</span>
          </template>
          <el-menu-item index="/request/list">需求列表</el-menu-item>
          <el-menu-item index="/request/create">创建需求</el-menu-item>
        </el-sub-menu>

        <!-- 调拨管理 -->
        <el-sub-menu index="/transfer">
          <template #title>
            <el-icon><Switch /></el-icon>
            <span>调拨管理</span>
          </template>
          <el-menu-item index="/transfer/list">调拨单列表</el-menu-item>
          <el-menu-item index="/transfer/create">创建调拨单</el-menu-item>
        </el-sub-menu>

        <!-- 报废管理 -->
        <el-sub-menu index="/scrap">
          <template #title>
            <el-icon><Delete /></el-icon>
            <span>报废管理</span>
          </template>
          <el-menu-item index="/scrap/list">报废单列表</el-menu-item>
          <el-menu-item index="/scrap/create">创建报废单</el-menu-item>
        </el-sub-menu>

        <!-- 退货管理 -->
        <el-sub-menu index="/return">
          <template #title>
            <el-icon><RefreshLeft /></el-icon>
            <span>退货管理</span>
          </template>
          <el-menu-item index="/return/list">退货单列表</el-menu-item>
          <el-menu-item index="/return/create">创建退货单</el-menu-item>
        </el-sub-menu>

        <!-- 报表统计 -->
        <el-sub-menu index="/report">
          <template #title>
            <el-icon><DataAnalysis /></el-icon>
            <span>报表统计</span>
          </template>
          <el-menu-item index="/report/summary">库存汇总</el-menu-item>
          <el-menu-item index="/report/turnover">周转率分析</el-menu-item>
          <el-menu-item index="/report/slow-moving">呆滞物料分析</el-menu-item>
          <el-menu-item index="/report/inventory-age">库龄分析</el-menu-item>
          <el-menu-item index="/report/reconciliation">数据对账</el-menu-item>
        </el-sub-menu>

        <!-- NC同步 -->
        <el-menu-item index="/nc/sync">
          <el-icon><Connection /></el-icon>
          <span>NC同步</span>
        </el-menu-item>

        <!-- 系统管理 -->
        <el-sub-menu index="/system">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>系统管理</span>
          </template>
          <el-menu-item index="/system/user">用户管理</el-menu-item>
          <el-menu-item index="/system/role">角色管理</el-menu-item>
          <el-menu-item index="/system/log">操作日志</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>

    <!-- 主体区域 -->
    <el-container>
      <!-- 顶部导航 -->
      <el-header class="header">
        <div class="header-left">
          <el-icon class="collapse-icon" @click="isCollapse = !isCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item
              >首页</el-breadcrumb-item
            >
            <el-breadcrumb-item v-if="currentRoute.meta.title">
              {{ currentRoute.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-icon><User /></el-icon>
              <span class="username">{{ userName }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="password">修改密码</el-dropdown-item>
                <el-dropdown-item divided command="logout"
                  >退出登录</el-dropdown-item
                >
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 内容区域 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script>
import { ref, computed } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useStore } from "@/stores";
import { ElMessage, ElMessageBox } from "element-plus";
import {
  HomeFilled,
  Box,
  OfficeBuilding,
  Goods,
  Bottom,
  Top,
  ShoppingCart,
  Document,
  Switch,
  Delete,
  RefreshLeft,
  DataAnalysis,
  Connection,
  Setting,
  User,
  ArrowDown,
  Fold,
  Expand,
} from "@element-plus/icons-vue";

export default {
  name: "Layout",
  components: {
    HomeFilled,
    Box,
    OfficeBuilding,
    Goods,
    Bottom,
    Top,
    ShoppingCart,
    Document,
    Switch,
    Delete,
    RefreshLeft,
    DataAnalysis,
    Connection,
    Setting,
    User,
    ArrowDown,
    Fold,
    Expand,
  },
  setup() {
    const router = useRouter();
    const route = useRoute();
    const store = useStore();
    const isCollapse = ref(false);

    const activeMenu = computed(() => route.path);
    const currentRoute = computed(() => route);
    const userName = computed(() => store.userName);

    const handleImageError = (e) => {
      e.target.style.display = "none";
    };

    const handleCommand = async (command) => {
      if (command === "logout") {
        try {
          await ElMessageBox.confirm("确定要退出登录吗？", "提示", {
            confirmButtonText: "确定",
            cancelButtonText: "取消",
            type: "warning",
          });
          store.logout();
          router.push("/login");
          ElMessage.success("已退出登录");
        } catch (e) {
          // 用户取消
        }
      } else if (command === "password") {
        router.push("/profile");
      } else if (command === "profile") {
        router.push("/profile");
      }
    };

    return {
      isCollapse,
      activeMenu,
      currentRoute,
      userName,
      handleImageError,
      handleCommand,
    };
  },
};
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.sidebar {
  background-color: #1a365d;
  overflow-x: hidden;
  transition: width 0.3s;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #122744;
  color: #fff;
}

.logo-img {
  height: 40px;
  margin-right: 10px;
}

.logo-text {
  font-size: 18px;
  font-weight: 600;
}

.logo-text-mini {
  font-size: 16px;
  font-weight: 600;
}

.sidebar-menu {
  border-right: none;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  padding: 0 20px;
}

.header-left {
  display: flex;
  align-items: center;
}

.collapse-icon {
  font-size: 20px;
  cursor: pointer;
  margin-right: 20px;
  color: #606266;
}

.collapse-icon:hover {
  color: #409eff;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 0 10px;
}

.username {
  margin: 0 5px;
}

.main-content {
  background-color: #f0f2f5;
  padding: 20px;
  min-height: calc(100vh - 60px);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
