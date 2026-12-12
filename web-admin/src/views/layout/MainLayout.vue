<template>
  <el-container class="main-layout" :class="{ 'mobile-menu-open': mobileMenuOpen }">
    <!-- 移动端遮罩 -->
    <div v-if="mobileMenuOpen" class="mobile-overlay" @click="closeMobileMenu"></div>

    <!-- 侧边栏 -->
    <el-aside :width="sidebarWidth" class="sidebar" :class="{ 'mobile-show': mobileMenuOpen }">
      <div class="logo">
        <div class="logo-icon">
          <svg viewBox="0 0 48 48" width="32" height="32" fill="none">
            <rect x="4" y="20" width="10" height="24" rx="2" fill="#3b82f6" opacity="0.7"/>
            <rect x="19" y="12" width="10" height="32" rx="2" fill="#1a56db" opacity="0.9"/>
            <rect x="34" y="4" width="10" height="40" rx="2" fill="#60a5fa"/>
          </svg>
        </div>
        <transition name="fade-text">
          <span v-if="!isCollapse" class="title">矿山智能仓储</span>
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
        @select="closeMobileMenu"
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
          <!-- 移动端：汉堡菜单按钮 -->
          <span class="mobile-hamburger" @click="toggleMobileMenu">
            <svg v-if="!mobileMenuOpen" width="24" height="24" viewBox="0 0 24 24" fill="none">
              <rect x="3" y="5" width="18" height="2.2" rx="1.1" fill="#4f7eff"/>
              <rect x="3" y="11" width="18" height="2.2" rx="1.1" fill="#4f7eff"/>
              <rect x="3" y="17" width="18" height="2.2" rx="1.1" fill="#4f7eff"/>
            </svg>
            <svg v-else width="24" height="24" viewBox="0 0 24 24" fill="none">
              <line x1="6" y1="6" x2="18" y2="18" stroke="#4f7eff" stroke-width="2.2" stroke-linecap="round"/>
              <line x1="18" y1="6" x2="6" y2="18" stroke="#4f7eff" stroke-width="2.2" stroke-linecap="round"/>
            </svg>
          </span>
          <!-- 桌面端：折叠按钮 -->
          <el-icon class="collapse-btn desktop-collapse" @click="isCollapse = !isCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/" class="breadcrumb-hide-mobile">
            <el-breadcrumb-item to="/">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentRoute.meta.title">
              {{ currentRoute.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <!-- 通知铃铛 -->
          <el-badge :value="unreadCount" :hidden="!unreadCount" :max="99" class="bell-badge">
            <el-icon :size="20" class="bell-icon" @click="$router.push('/system/notification')"><Bell /></el-icon>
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
  Menu, Close,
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
    Menu, Close,
  },
  setup() {
    const store = useStore();
    const router = useRouter();
    const route = useRoute();
    const isCollapse = ref(false);
    const mobileMenuOpen = ref(false);
    const isMobile = ref(window.innerWidth <= 768);
    const unreadCount = ref(0);
    let pollTimer = null;

    const sidebarWidth = computed(() => {
      if (isMobile.value) return mobileMenuOpen.value ? '220px' : '0px';
      return isCollapse.value ? '64px' : '220px';
    });

    const toggleMobileMenu = () => { mobileMenuOpen.value = !mobileMenuOpen.value; };
    const closeMobileMenu = () => { if (isMobile.value) mobileMenuOpen.value = false; };

    const onResize = () => {
      isMobile.value = window.innerWidth <= 768;
      if (!isMobile.value) mobileMenuOpen.value = false;
    };
    window.addEventListener('resize', onResize);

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
      isCollapse, mobileMenuOpen, sidebarWidth, unreadCount, userName, userRole,
      filteredMenus, currentRoute, activeMenu,
      handleCommand, toggleMobileMenu, closeMobileMenu,
    };
  },
};
</script>

<style scoped>
.main-layout { height: 100vh; }

/* ===== 侧边栏 ===== */
.sidebar {
  background: linear-gradient(180deg, #0c1222 0%, #111827 30%, #0f172a 100%);
  transition: width 0.35s var(--ease-in-out, cubic-bezier(0.65,0,0.35,1));
  overflow: hidden;
  display: flex;
  flex-direction: column;
  position: relative;
}
.sidebar::after {
  content: '';
  position: absolute;
  top: 0; right: 0; bottom: 0;
  width: 1px;
  background: linear-gradient(180deg,
    transparent 0%,
    rgba(79,126,255,0.25) 15%,
    rgba(79,126,255,0.08) 50%,
    rgba(79,126,255,0.02) 85%,
    transparent 100%);
  pointer-events: none;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 18px;
  flex-shrink: 0;
  border-bottom: 1px solid rgba(255,255,255,0.05);
  background: rgba(0,0,0,0.2);
}
.logo-icon {
  display: flex; align-items: center; flex-shrink: 0;
  filter: drop-shadow(0 2px 6px rgba(79,126,255,0.35));
}
.logo .title {
  font-size: 15.5px;
  font-weight: 700;
  color: #f1f5f9;
  white-space: nowrap;
  letter-spacing: 0.4px;
}

/* 菜单 */
.sidebar-menu {
  border-right: none !important;
  flex: 1;
  overflow-y: auto;
  padding: 10px 4px;
  background: transparent !important;
}
.sidebar-menu :deep(.el-menu-item),
.sidebar-menu :deep(.el-sub-menu__title) {
  height: 40px;
  line-height: 40px;
  margin: 2px 8px;
  border-radius: 8px;
  transition: all 0.2s var(--ease-out, cubic-bezier(0.16,1,0.3,1));
  font-size: 13.5px;
  color: #9ca3af !important;
}
.sidebar-menu :deep(.el-menu-item:hover),
.sidebar-menu :deep(.el-sub-menu__title:hover) {
  background-color: rgba(255,255,255,0.06) !important;
  color: #d1d5db !important;
}
.sidebar-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, rgba(79,126,255,0.25), rgba(79,126,255,0.12)) !important;
  color: #ffffff !important;
  font-weight: 600;
  box-shadow:
    0 0 0 1px rgba(79,126,255,0.2),
    inset 0 1px 0 rgba(255,255,255,0.05);
  letter-spacing: 0.2px;
}
.sidebar-menu :deep(.el-menu-item.is-active .el-icon) {
  color: #93b5ff !important;
}
.sidebar-menu :deep(.el-sub-menu.is-active > .el-sub-menu__title) {
  color: #93b5ff !important;
  font-weight: 600;
}
.sidebar-menu :deep(.el-menu-item .el-icon),
.sidebar-menu :deep(.el-sub-menu__title .el-icon) {
  font-size: 17px;
  color: #6b7280;
  transition: all 0.2s ease;
}
.sidebar-menu :deep(.el-menu-item:hover .el-icon),
.sidebar-menu :deep(.el-sub-menu__title:hover .el-icon) {
  color: #9ca3af;
  transform: scale(1.08);
}
.sidebar-menu :deep(.el-menu-item.is-active .el-icon) { color: #93b5ff !important; }

/* 子菜单 */
.sidebar-menu :deep(.el-menu--inline) {
  background: rgba(0,0,0,0.12) !important;
  border-radius: 6px;
  margin: 0 12px;
  padding: 4px 0 !important;
}
.sidebar-menu :deep(.el-menu--inline .el-menu-item) {
  padding-left: 52px !important;
  margin: 1px 4px;
  font-size: 14px !important;
  height: 38px !important;
  line-height: 38px !important;
  text-align: center;
  justify-content: center;
}
.sidebar-menu :deep(.el-menu--inline .el-menu-item.is-active) {
  background: rgba(79,126,255,0.18) !important;
  box-shadow: 0 0 0 1px rgba(79,126,255,0.15);
}

/* 折叠 */
.sidebar-menu :deep(.el-menu--collapse .el-menu-item) {
  margin: 2px auto; width: 40px; padding: 0 !important; justify-content: center;
}
.sidebar-menu :deep(.el-menu--collapse .el-sub-menu__title) {
  margin: 2px auto; width: 40px; padding: 0 !important; justify-content: center;
}

/* ===== 顶部导航 ===== */
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(255,255,255,0.92);
  backdrop-filter: blur(20px) saturate(1.5);
  -webkit-backdrop-filter: blur(20px) saturate(1.5);
  border-bottom: 1px solid rgba(0,0,0,0.06);
  padding: 0 24px;
  height: 56px !important;
  box-shadow: 0 1px 2px rgba(0,0,0,0.03);
  position: relative;
  z-index: 10;
}

.header-left { display: flex; align-items: center; gap: 16px; }

.collapse-btn {
  font-size: 18px;
  cursor: pointer;
  color: #9ca3af;
  padding: 6px;
  border-radius: 8px;
  transition: all 0.2s ease;
}
.collapse-btn:hover {
  color: var(--primary, #4f7eff);
  background: #f0f4ff;
}

.header-right { display: flex; align-items: center; gap: 18px; }
.bell-badge { cursor: pointer; }
.bell-icon {
  color: #9ca3af;
  transition: all 0.2s ease;
  font-size: 18px;
}
.bell-icon:hover {
  color: var(--primary, #4f7eff);
  transform: scale(1.08);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 5px 12px 5px 5px;
  border-radius: 10px;
  transition: all 0.2s ease;
  border: 1px solid transparent;
}
.user-info:hover {
  background: #f9fafb;
  border-color: #e5e7eb;
  box-shadow: 0 2px 6px rgba(0,0,0,0.03);
}
.user-avatar {
  background: linear-gradient(135deg, #4f7eff, #7b9aff);
  color: #fff;
  font-weight: 700;
  font-size: 13px;
  box-shadow: 0 2px 6px rgba(79,126,255,0.25);
}
.username { color: #111827; font-size: 13.5px; font-weight: 600; }
.arrow { font-size: 13px; color: #9ca3af; transition: transform 0.2s ease; }
.user-info:hover .arrow { transform: rotate(180deg); }

/* ===== 内容区 ===== */
.main-content {
  background:
    radial-gradient(ellipse at 15% 0%, rgba(79,126,255,0.025) 0%, transparent 55%),
    radial-gradient(ellipse at 85% 100%, rgba(124,111,247,0.015) 0%, transparent 55%),
    #f0f2f5;
  padding: 24px;
  overflow-y: auto;
}

/* 页面切换动画 */
.page-fade-enter-active { transition: all 0.3s var(--ease-out, cubic-bezier(0.16,1,0.3,1)); }
.page-fade-leave-active { transition: all 0.15s var(--ease-out, cubic-bezier(0.16,1,0.3,1)); }
.page-fade-enter-from { opacity: 0; transform: translateY(12px); }
.page-fade-leave-to { opacity: 0; transform: translateY(-6px); }

/* logo文字淡入 */
.fade-text-enter-active { transition: all 0.3s ease; }
.fade-text-leave-active { transition: all 0.15s ease; }
.fade-text-enter-from { opacity: 0; transform: translateX(-8px); }
.fade-text-leave-to { opacity: 0; }

/* ===== Mobile ===== */
/* 移动端遮罩 */
.mobile-overlay {
  display: none;
}

/* 桌面端：隐藏汉堡按钮 */
.mobile-hamburger { display: none; cursor: pointer; padding: 5px; border-radius: 8px; transition: background 0.15s; }
.mobile-hamburger:hover { background: #eff6ff; }

@media (max-width: 768px) {
  /* 汉堡按钮显示 */
  .mobile-hamburger { display: flex !important; align-items: center; }
  .desktop-collapse { display: none !important; }
  .breadcrumb-hide-mobile .el-breadcrumb__item:first-child { display: none !important; }
  .el-breadcrumb__separator:first-of-type { display: none !important; }

  /* 侧边栏：隐藏在左侧 */
  .sidebar {
    position: fixed !important;
    left: -240px; top: 0; bottom: 0;
    z-index: 200;
    width: 220px !important;
    transition: left 0.3s ease !important;
    box-shadow: none;
  }
  .sidebar.mobile-show { left: 0; box-shadow: 4px 0 30px rgba(0,0,0,0.4); }

  /* 遮罩 */
  .mobile-overlay {
    display: block;
    position: fixed; inset: 0;
    background: rgba(0,0,0,0.4);
    z-index: 150;
    animation: fadeIn 0.2s ease;
  }

  /* 顶栏 */
  .header { padding: 0 14px !important; height: 48px !important; position: relative; z-index: 10; }
  .header-left { gap: 10px !important; }
  .username { display: none !important; }
  .user-info { padding: 2px 6px !important; }
  .bell-icon { font-size: 17px !important; }

  /* 面包屑 */
  .el-breadcrumb { font-size: 12px !important; max-width: 120px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

  /* 内容区 */
  .main-content { padding: 12px !important; }

  /* logo */
  .logo { padding: 0 16px !important; height: 48px !important; }
  .logo .title { font-size: 14px !important; }
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
</style>
