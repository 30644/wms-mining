<template>
  <el-container class="main-layout">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="sidebar">
      <div class="logo">
        <div class="logo-icon">
          <svg viewBox="0 0 48 48" width="32" height="32" fill="none">
            <rect x="4" y="20" width="10" height="24" rx="2" fill="#3b82f6" opacity="0.7"/>
            <rect x="19" y="12" width="10" height="32" rx="2" fill="#1a56db" opacity="0.9"/>
            <rect x="34" y="4" width="10" height="40" rx="2" fill="#60a5fa"/>
          </svg>
        </div>
        <transition name="fade-text">
          <span v-if="!isCollapse" class="title">WMS 仓储管理</span>
        </transition>
      </div>

      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        router
        class="sidebar-menu"
        background-color="transparent"
        text-color="#94a3b8"
        active-text-color="#fff"
      >
        <template v-for="menu in filteredMenus">
          <el-sub-menu v-if="menu.children?.length" :key="menu.path" :index="menu.path">
            <template #title>
              <el-icon><component :is="menu.icon" /></el-icon>
              <span>{{ menu.title }}</span>
            </template>
            <el-menu-item v-for="child in menu.children" :key="child.path" :index="child.path">
              <el-icon><component :is="child.icon" /></el-icon>
              <span>{{ child.title }}</span>
            </el-menu-item>
          </el-sub-menu>

          <el-menu-item v-else :key="menu.path" :index="menu.path">
            <el-icon><component :is="menu.icon" /></el-icon>
            <span>{{ menu.title }}</span>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <!-- 主体 -->
    <el-container>
      <!-- 顶部导航 -->
      <el-header class="header">
        <div class="header-left">
          <el-icon class="collapse-btn" @click="isCollapse = !isCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item to="/">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentRoute.meta.title">
              {{ currentRoute.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <!-- 通知铃铛 -->
          <el-badge :value="unreadCount" :hidden="!unreadCount" :max="99" class="bell-badge">
            <el-icon :size="20" class="bell-icon" @click="$router.push('/system/notifications')"><Bell /></el-icon>
          </el-badge>

          <!-- 用户 -->
          <el-dropdown @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="30" class="user-avatar">{{ userName?.charAt(0) }}</el-avatar>
              <span class="username">{{ userName }}</span>
              <el-icon class="arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile"><el-icon><User /></el-icon>个人中心</el-dropdown-item>
                <el-dropdown-item command="settings"><el-icon><Setting /></el-icon>系统设置</el-dropdown-item>
                <el-dropdown-item divided command="logout"><el-icon><SwitchButton /></el-icon>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 内容 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script>
import { computed, ref, onMounted, onBeforeUnmount } from "vue";
import { useStore } from "@/stores";
import { useRouter, useRoute } from "vue-router";
import {
  Fold, Expand, ArrowDown, User, Setting, SwitchButton,
  Box, OfficeBuilding, Goods, Bottom, Top, ShoppingCart,
  Document, Switch, Delete, RefreshLeft, DataAnalysis,
  Connection, HomeFilled, EditPen, CircleCheck, Bell, Tools,
} from "@element-plus/icons-vue";
import { filterMenusByRole, MENU_CONFIG } from "@/config/permissions";
import { notificationAPI } from "@/api/services";

export default {
  name: "MainLayout",
  components: {
    Fold, Expand, ArrowDown, User, Setting, SwitchButton,
    Box, OfficeBuilding, Goods, Bottom, Top, ShoppingCart,
    Document, Switch, Delete, RefreshLeft, DataAnalysis,
    Connection, HomeFilled, EditPen, CircleCheck, Bell, Tools,
  },
  setup() {
    const store = useStore();
    const router = useRouter();
    const route = useRoute();
    const isCollapse = ref(false);
    const unreadCount = ref(0);
    let pollTimer = null;

    const fetchUnreadCount = async () => {
      try {
        const res = await notificationAPI.unreadCount();
        unreadCount.value = res.data?.count || 0;
      } catch (e) { /* silent */ }
    };

    const userName = computed(() => store.userName);
    const userRole = computed(() => store.userRole);
    const filteredMenus = computed(() => filterMenusByRole(MENU_CONFIG, userRole.value));
    const currentRoute = computed(() => route);
    const activeMenu = computed(() => route.path);

    const handleCommand = async (cmd) => {
      if (cmd === "logout") { store.logout(); router.push("/login"); }
      else if (cmd === "profile") router.push("/profile");
      else if (cmd === "settings") router.push("/system/user");
    };

    onMounted(() => {
      fetchUnreadCount();
      pollTimer = setInterval(fetchUnreadCount, 60000);
    });
    onBeforeUnmount(() => {
      if (pollTimer) clearInterval(pollTimer);
    });

    return {
      isCollapse, unreadCount, userName, userRole,
      filteredMenus, currentRoute, activeMenu,
      handleCommand,
    };
  },
};
</script>

<style scoped>
.main-layout { height: 100vh; }

/* ===== 侧边栏 ===== */
.sidebar {
  background: #0f172a;
  transition: width 0.25s ease;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(255,255,255,0.04);
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 16px;
  flex-shrink: 0;
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
.logo-icon {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}
.logo .title {
  font-size: 16px;
  font-weight: 700;
  color: #f1f5f9;
  white-space: nowrap;
  letter-spacing: 0.5px;
}

/* 菜单 */
.sidebar-menu {
  border-right: none !important;
  flex: 1;
  overflow-y: auto;
  padding: 8px 0;
  background: transparent !important;
}
.sidebar-menu :deep(.el-menu-item),
.sidebar-menu :deep(.el-sub-menu__title) {
  height: 44px;
  line-height: 44px;
  margin: 2px 8px;
  border-radius: 8px;
  transition: all 0.15s ease;
}
.sidebar-menu :deep(.el-menu-item:hover),
.sidebar-menu :deep(.el-sub-menu__title:hover) {
  background-color: rgba(255,255,255,0.06) !important;
}
.sidebar-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, #1a56db, #3b82f6) !important;
  color: #fff !important;
  font-weight: 500;
  box-shadow: 0 4px 12px rgba(26,86,219,0.3);
}
.sidebar-menu :deep(.el-menu-item.is-active .el-icon) { color: #fff !important; }
.sidebar-menu :deep(.el-sub-menu.is-active > .el-sub-menu__title) { color: #60a5fa !important; }
.sidebar-menu :deep(.el-menu-item .el-icon),
.sidebar-menu :deep(.el-sub-menu__title .el-icon) { font-size: 18px; }

/* 子菜单缩进 */
.sidebar-menu :deep(.el-menu--inline .el-menu-item) {
  padding-left: 48px !important;
  margin: 1px 8px;
}
.sidebar-menu :deep(.el-menu--inline .el-menu-item.is-active) {
  background: linear-gradient(135deg, #1a56db, #3b82f6) !important;
}

/* 折叠时 */
.sidebar-menu :deep(.el-menu--collapse .el-menu-item) {
  margin: 2px auto;
  width: 44px;
  padding: 0 !important;
  justify-content: center;
}
.sidebar-menu :deep(.el-menu--collapse .el-sub-menu__title) {
  margin: 2px auto;
  width: 44px;
  padding: 0 !important;
  justify-content: center;
}

/* ===== 顶部导航 ===== */
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(255,255,255,0.85);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid #f1f5f9;
  padding: 0 20px;
  height: 56px !important;
}

.header-left { display: flex; align-items: center; gap: 14px; }

.collapse-btn {
  font-size: 18px;
  cursor: pointer;
  color: #64748b;
  padding: 4px;
  border-radius: 6px;
  transition: all 0.15s;
}
.collapse-btn:hover { color: var(--primary); background: #f1f5f9; }

.header-right { display: flex; align-items: center; gap: 16px; }
.bell-badge { cursor: pointer; }
.bell-icon { color: #606266; transition: color 0.2s; }
.bell-icon:hover { color: #409eff; }

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 10px;
  border-radius: 8px;
  transition: background 0.15s;
}
.user-info:hover { background: #f1f5f9; }
.user-avatar { background: linear-gradient(135deg, #1a56db, #3b82f6); color: #fff; font-weight: 600; font-size: 14px; }
.username { color: #1e293b; font-size: 14px; font-weight: 500; }
.arrow { font-size: 14px; color: #94a3b8; }

/* ===== 内容区 ===== */
.main-content {
  background: #f1f5f9;
  padding: 20px;
  overflow-y: auto;
}

/* 页面切换动画 */
.page-fade-enter-active { transition: opacity 0.2s ease, transform 0.2s ease; }
.page-fade-leave-active { transition: opacity 0.15s ease, transform 0.15s ease; }
.page-fade-enter-from { opacity: 0; transform: translateY(8px); }
.page-fade-leave-to { opacity: 0; transform: translateY(-4px); }

/* logo文字淡入 */
.fade-text-enter-active, .fade-text-leave-active { transition: opacity 0.15s ease; }
.fade-text-enter-from, .fade-text-leave-to { opacity: 0; }
</style>
