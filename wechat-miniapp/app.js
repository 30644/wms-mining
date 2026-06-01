/**
 * 小程序入口文件
 */
App({
  onLaunch: function () {
    // 检查登录状态
    this.checkLoginStatus();
  },

  globalData: {
    userInfo: null,
    token: null,
  },

  // 检查登录状态
  checkLoginStatus: function () {
    const token = wx.getStorageSync("wms_token");
    const user = wx.getStorageSync("wms_user");

    if (token && user) {
      this.globalData.token = token;
      this.globalData.userInfo = user;
    } else {
      // 未登录，跳转到登录页
      wx.reLaunch({
        url: "/pages/login/login",
      });
    }
  },

  // 登录成功处理
  loginSuccess: function (token, user) {
    this.globalData.token = token;
    this.globalData.userInfo = user;
    wx.setStorageSync("wms_token", token);
    wx.setStorageSync("wms_user", user);
  },

  // 退出登录
  logout: function () {
    this.globalData.token = null;
    this.globalData.userInfo = null;
    wx.removeStorageSync("wms_token");
    wx.removeStorageSync("wms_user");
    wx.reLaunch({
      url: "/pages/login/login",
    });
  },
});
