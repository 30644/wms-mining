// filepath: web-admin/src/stores/index.js
import { defineStore } from "pinia";
import axios from "axios";
import { getPermissionsByRole } from "../config/permissions";

export const useStore = defineStore("main", {
  state: () => ({
    user: JSON.parse(localStorage.getItem("wms_user") || "null"),
    token: localStorage.getItem("wms_token") || "",
    permissions: JSON.parse(localStorage.getItem("wms_permissions") || "[]"),
    warehouses: [],
    materials: [],
    categories: [],
    menus: [],
    dataPermissions: {
      warehouseIds: [],
    },
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    userRole: (state) => state.user?.role || "",
    userName: (state) => state.user?.username || "",
    hasPermission: (state) => (permission) => {
      if (!permission) return true;
      if (state.user?.role === "super_admin" || state.user?.is_admin) {
        return true;
      }
      return state.permissions.includes(permission);
    },
    hasAnyPermission: (state) => (permissions) => {
      if (!permissions || permissions.length === 0) return true;
      if (state.user?.role === "super_admin" || state.user?.is_admin) {
        return true;
      }
      return permissions.some((p) => state.permissions.includes(p));
    },
    allowedWarehouseIds: (state) => {
      if (state.user?.role === "super_admin" || state.user?.is_admin) {
        return state.warehouses.map((w) => w.id);
      }
      return state.dataPermissions.warehouseIds;
    },
  },

  actions: {
    setUser(user) {
      this.user = user;
      if (user) {
        localStorage.setItem("wms_user", JSON.stringify(user));
        if (user.warehouse_ids) {
          this.dataPermissions.warehouseIds = user.warehouse_ids;
        }
      } else {
        localStorage.removeItem("wms_user");
      }
    },

    setToken(token) {
      this.token = token;
      if (token) {
        localStorage.setItem("wms_token", token);
      } else {
        localStorage.removeItem("wms_token");
      }
    },

    setPermissions(permissions) {
      this.permissions = permissions;
      localStorage.setItem("wms_permissions", JSON.stringify(permissions));
    },

    setWarehouses(warehouses) {
      this.warehouses = warehouses;
    },

    setMaterials(materials) {
      this.materials = materials;
    },

    setCategories(categories) {
      this.categories = categories;
    },

    setMenus(menus) {
      this.menus = menus;
    },

    clearAuth() {
      this.user = null;
      this.token = "";
      this.permissions = [];
      this.menus = [];
      this.dataPermissions.warehouseIds = [];
      localStorage.removeItem("wms_user");
      localStorage.removeItem("wms_token");
      localStorage.removeItem("wms_permissions");
    },

    async login(credentials) {
      const res = await axios.post("/api/auth/login", credentials);
      const { token, access_token, user_id, username, real_name, role, department } = res.data.data;
      const finalToken = token || access_token;
      this.setToken(finalToken);

      const user = { id: user_id, username, real_name, role, department };
      this.setUser(user);

      const permissions = getPermissionsByRole(role);
      this.setPermissions(permissions);

      return user;
    },

    logout() {
      this.clearAuth();
    },

    async fetchWarehouses() {
      const res = await axios.get("/api/warehouse/warehouses");
      const list = res.data.data.list || res.data.data;
      this.setWarehouses(list);
      return list;
    },

    async fetchMaterials(params) {
      const res = await axios.get("/api/materials", { params });
      const list = res.data.data.list || res.data.data;
      this.setMaterials(list);
      return list;
    },

    async fetchCategories() {
      const res = await axios.get("/api/materials/categories");
      this.setCategories(res.data.data);
      return res.data.data;
    },

    hasWarehousePermission(warehouseId) {
      const { warehouseIds } = this.dataPermissions;
      if (this.user?.role === "super_admin" || this.user?.is_admin) {
        return true;
      }
      if (!warehouseIds || warehouseIds.length === 0) {
        return true;
      }
      return warehouseIds.includes(warehouseId);
    },
  },
});

export default useStore;
