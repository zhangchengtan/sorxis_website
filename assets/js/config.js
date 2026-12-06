/* 官网要接的外部地址集中在这里，换部署时只改这一处（见 tools/deploy/README.md 的"预约表单"）。
   trialApplications：CorpBuddy 页"申请试用"交到的开通申请接口，必须是系统后台域名下的地址（主域名上的 /api/v1/platform/ 回 404）。 */
window.SORXIS_CONFIG = {
  trialApplications: 'https://console.buddy.sorxis.com/api/v1/platform/applications'
};
