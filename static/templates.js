/* Canonical 3 enterprise themes, 4 preloaded generic templates, and 1600x900 pure-vector SVG renderer.
 * 100% system fonts only. Zero external URLs or CDNs. Identical geometry to diagram_engine.py & pptx_exporter.py.
 */
(function (global) {
  "use strict";

  const CANVAS_W = 1600;
  const CANVAS_H = 900;
  const SYSTEM_FONT_STACK =
    '-apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif';
  const SVG_NS = ["http:", "", "www.w3.org", "2000", "svg"].join("/");

  const ACCENT_PALETTE = {
    navy: { label: "深海蓝", main: "#1E3A8A", soft: "#EFF6FF", border: "#BFDBFE", dark_soft: "#172554", dark_border: "#1D4ED8" },
    blue: { label: "政企蓝", main: "#2563EB", soft: "#EFF6FF", border: "#93C5FD", dark_soft: "#172554", dark_border: "#3B82F6" },
    sky: { label: "天青蓝", main: "#0284C7", soft: "#F0F9FF", border: "#BAE6FD", dark_soft: "#0C2D48", dark_border: "#38BDF8" },
    teal: { label: "青碧绿", main: "#0D9488", soft: "#F0FDFA", border: "#99F6E4", dark_soft: "#113635", dark_border: "#2DD4BF" },
    emerald: { label: "翡翠绿", main: "#059669", soft: "#ECFDF5", border: "#A7F3D0", dark_soft: "#0B3529", dark_border: "#34D399" },
    indigo: { label: "靛紫蓝", main: "#4F46E5", soft: "#EEF2FF", border: "#C7D2FE", dark_soft: "#1E1B4B", dark_border: "#818CF8" },
    amber: { label: "琥珀橙", main: "#D97706", soft: "#FFFBEB", border: "#FDE68A", dark_soft: "#3B260A", dark_border: "#FBBF24" },
    crimson: { label: "电信红", main: "#C8102E", soft: "#FFF1F2", border: "#FECDD3", dark_soft: "#450A15", dark_border: "#FB7185" },
    slate: { label: "岩灰蓝", main: "#475569", soft: "#F8FAFC", border: "#CBD5E1", dark_soft: "#1E293B", dark_border: "#64748B" },
  };

  const THEMES = {
    enterprise_blue: {
      id: "enterprise_blue",
      name: "政企深蓝分层",
      dark: false,
      bg: "#F8FAFC",
      header_bg: "#0F3D8C",
      header_accent: "#38BDF8",
      header_title: "#FFFFFF",
      header_sub: "#DBEAFE",
      header_pill_bg: "#1D4ED8",
      header_pill_text: "#FFFFFF",
      layer_bg: "#FFFFFF",
      layer_border: "#CBD5E1",
      card_bg: "#F8FAFC",
      card_border: "#CBD5E1",
      text_primary: "#0F172A",
      text_secondary: "#334155",
      text_muted: "#64748B",
      sidebar_bg: "#EFF6FF",
      sidebar_border: "#93C5FD",
      connector: "#2563EB",
      footer_bg: "#0F295C",
      footer_badge_bg: "#2563EB",
      footer_badge_text: "#FFFFFF",
      footer_text: "#F8FAFC",
    },
    telecom_red: {
      id: "telecom_red",
      name: "中国电信红白汇报",
      dark: false,
      bg: "#FFFFFF",
      header_bg: "#C8102E",
      header_accent: "#FDE047",
      header_title: "#FFFFFF",
      header_sub: "#FFE4E6",
      header_pill_bg: "#9F1239",
      header_pill_text: "#FFFFFF",
      layer_bg: "#FAFAFA",
      layer_border: "#E2E8F0",
      card_bg: "#FFFFFF",
      card_border: "#CBD5E1",
      text_primary: "#111827",
      text_secondary: "#374151",
      text_muted: "#6B7280",
      sidebar_bg: "#FFF1F2",
      sidebar_border: "#FDA4AF",
      connector: "#C8102E",
      footer_bg: "#FFF1F2",
      footer_badge_bg: "#C8102E",
      footer_badge_text: "#FFFFFF",
      footer_text: "#111827",
    },
    keynote_dark: {
      id: "keynote_dark",
      name: "发布会暗夜大屏",
      dark: true,
      bg: "#0B1120",
      header_bg: "#111C33",
      header_accent: "#38BDF8",
      header_title: "#F8FAFC",
      header_sub: "#94A3B8",
      header_pill_bg: "#1D4ED8",
      header_pill_text: "#E0F2FE",
      layer_bg: "#111827",
      layer_border: "#1F2937",
      card_bg: "#162033",
      card_border: "#293750",
      text_primary: "#F1F5F9",
      text_secondary: "#CBD5E1",
      text_muted: "#94A3B8",
      sidebar_bg: "#111C33",
      sidebar_border: "#1E3A8A",
      connector: "#38BDF8",
      footer_bg: "#111C33",
      footer_badge_bg: "#0284C7",
      footer_badge_text: "#FFFFFF",
      footer_text: "#E2E8F0",
    },
  };

  const TEMPLATES = [
    {
      id: "ai_gateway_layered",
      name: "AI 网关与智能体分层平台架构",
      shortName: "分层平台架构",
      badge: "总体架构视图",
      layout: "layered",
      theme: "enterprise_blue",
      title: "企业级 AI 网关与智能体平台总体架构",
      subtitle: "统一模型接入、业务编排、安全合规与运维计量四层解耦",
      showConnectors: true,
      leftSidebar: {
        enabled: true,
        title: "安全认证与合规护航",
        color: "crimson",
        items: [
          "统一身份认证 (SSO / OAuth2)",
          "敏感词与隐私数据脱敏拦截",
          "分级分权与租户隔离策略",
          "调用内容留痕与合规审计",
        ],
      },
      rightSidebar: {
        enabled: true,
        title: "运维监控与计量治理",
        color: "teal",
        items: [
          "Token 额度配额与成本分摊",
          "全链路延迟与错误率告警",
          "多模型健康探针与自动熔断",
          "提示词版本灰度与效果评测",
        ],
      },
      layers: [
        {
          id: "layer-1",
          title: "场景应用层",
          subtitle: "面向一线与管理场景",
          color: "blue",
          column: "left",
          recommended: false,
          cards: [
            { id: "c11", title: "智能客服与知识问答", color: "blue", tags: ["多轮问答", "工单辅助", "话术推荐"] },
            { id: "c12", title: "汇报材料与公文助手", color: "indigo", tags: ["大纲生成", "排版校验", "纪要提炼"] },
            { id: "c13", title: "研发代码与运维助手", color: "sky", tags: ["故障定位", "脚本审查", "日志分析"] },
          ],
        },
        {
          id: "layer-2",
          title: "智能体编排层",
          subtitle: "流程编排与工具调用",
          color: "indigo",
          column: "left",
          recommended: false,
          cards: [
            { id: "c21", title: "工作流编排引擎", color: "indigo", tags: ["节点编排", "人工确认", "失败重试"] },
            { id: "c22", title: "标准工具协议 (MCP)", color: "blue", tags: ["统一接口", "沙箱执行", "权限校验"] },
            { id: "c23", title: "企业知识库检索 (RAG)", color: "teal", tags: ["文档切片", "混合检索", "来源溯源"] },
          ],
        },
        {
          id: "layer-3",
          title: "AI 统一网关层",
          subtitle: "路由、限流与协议适配",
          color: "navy",
          column: "right",
          recommended: false,
          cards: [
            { id: "c31", title: "OpenAI 兼容协议适配", color: "navy", tags: ["统一 SDK", "流式转发", "格式转换"] },
            { id: "c32", title: "智能路由与故障切换", color: "sky", tags: ["按任务分流", "主备切换", "语义缓存"] },
            { id: "c33", title: "并发限流与配额管控", color: "amber", tags: ["租户限速", "预算熔断", "高峰削峰"] },
          ],
        },
        {
          id: "layer-4",
          title: "模型与算力底座",
          subtitle: "多元异构模型供给",
          color: "slate",
          column: "right",
          recommended: false,
          cards: [
            { id: "c41", title: "私有化开源大模型", color: "slate", tags: ["内网部署", "低延迟推理", "数据不出域"] },
            { id: "c42", title: "云端旗舰推理模型", color: "blue", tags: ["复杂推理", "长文本分析", "多模态理解"] },
            { id: "c43", title: "异构算力调度池", color: "emerald", tags: ["弹性扩缩容", "显存优化", "多机集群"] },
          ],
        },
      ],
      footer: {
        enabled: true,
        badge: "核心结论",
        text: "通过统一 AI 网关收口模型调用，实现「应用可复用、模型可替换、安全可审计、成本可核算」的集约化建设目标。",
      },
    },
    {
      id: "security_dual_column",
      name: "安全防护与权限治理双栏框架",
      shortName: "安全双栏框架",
      badge: "双栏治理框架",
      layout: "dual_column",
      theme: "telecom_red",
      title: "政企 AI 安全防护与分级权限治理双栏框架",
      subtitle: "左栏抓「技术主动拦截」，右栏抓「制度分级授权」，形成双轮闭环",
      showConnectors: true,
      leftSidebar: { enabled: false, title: "护航栏", color: "crimson", items: ["统一审计"] },
      rightSidebar: { enabled: false, title: "监控栏", color: "blue", items: ["实时告警"] },
      layers: [
        {
          id: "dl-1",
          title: "接入边界与数据防泄漏",
          subtitle: "技术防护 · 第一道防线",
          color: "crimson",
          column: "left",
          recommended: false,
          cards: [
            { id: "dc1", title: "敏感信息自动脱敏", color: "crimson", tags: ["手机号/证件号识别", "涉密词阻断", "上传前扫描"] },
            { id: "dc2", title: "提示词注入攻击防护", color: "amber", tags: ["越狱指令拦截", "输出合规校验", "高危动作拦截"] },
          ],
        },
        {
          id: "dl-2",
          title: "模型隔离与链路加密",
          subtitle: "技术防护 · 第二道防线",
          color: "navy",
          column: "left",
          recommended: false,
          cards: [
            { id: "dc3", title: "内外网分区部署", color: "navy", tags: ["生产数据不出域", "专用加密通道", "零明文落盘"] },
            { id: "dc4", title: "全链路留痕溯源", color: "blue", tags: ["请求日志归档", "异常调用告警", "水印追踪"] },
          ],
        },
        {
          id: "dr-1",
          title: "角色分级与最小权限授权",
          subtitle: "权限治理 · 管住人与权限",
          color: "blue",
          column: "right",
          recommended: false,
          cards: [
            { id: "dc5", title: "三类账号分层授权", color: "blue", tags: ["普通员工只读", "业务骨干可编排", "管理员独立审批"] },
            { id: "dc6", title: "知识库文档级权限", color: "indigo", tags: ["按部门可见", "密级标签继承", "离职自动回收"] },
          ],
        },
        {
          id: "dr-2",
          title: "常态化合规评测与应急响应",
          subtitle: "权限治理 · 管住持续运营",
          color: "emerald",
          column: "right",
          recommended: false,
          cards: [
            { id: "dc7", title: "上线前红队安全评测", color: "emerald", tags: ["百项对抗用例", "合规基线打分", "未达标不上线"] },
            { id: "dc8", title: "分钟级熔断与应急回滚", color: "teal", tags: ["一键切降级模型", "黑名单实时生效", "季度演练复盘"] },
          ],
        },
      ],
      footer: {
        enabled: true,
        badge: "治理原则",
        text: "坚持「最小权限、数据分类、全程可审、一键熔断」，确保大模型能力安全可控地赋能一线业务。",
      },
    },
    {
      id: "collab_swimlane",
      name: "业务流程与跨部门协同泳道图",
      shortName: "协同泳道图",
      badge: "四阶段协同流程",
      layout: "swimlane",
      theme: "enterprise_blue",
      title: "AI 场景立项落地与跨部门协同四阶段泳道图",
      subtitle: "明确业务、研发、安全与运维四方交接物，压缩端到端上线周期至 6 周",
      showConnectors: true,
      leftSidebar: { enabled: false, title: "左栏", color: "blue", items: [] },
      rightSidebar: { enabled: false, title: "右栏", color: "teal", items: [] },
      layers: [
        {
          id: "sw-1",
          title: "01 需求梳理与立项",
          subtitle: "第 1 周 · 业务牵头",
          color: "blue",
          column: "left",
          recommended: false,
          cards: [
            { id: "sc1", title: "业务部门：痛点定义", color: "blue", tags: ["梳理高频场景", "明确量化提效目标"] },
            { id: "sc2", title: "项目管理：价值评估", color: "indigo", tags: ["排定优先级清单", "确认试点范围"] },
            { id: "sc3", title: "阶段产出物", color: "slate", tags: ["《场景需求说明书》", "验收 KPI 基线"] },
          ],
        },
        {
          id: "sw-2",
          title: "02 方案设计与评审",
          subtitle: "第 2 周 · 架构与安全",
          color: "indigo",
          column: "left",
          recommended: false,
          cards: [
            { id: "sc4", title: "研发团队：技术选型", color: "indigo", tags: ["确定模型与接口", "设计知识库切片"] },
            { id: "sc5", title: "安全部门：合规审查", color: "crimson", tags: ["数据脱敏方案评审", "接口权限边界核定"] },
            { id: "sc6", title: "阶段产出物", color: "slate", tags: ["《总体架构设计书》", "安全评审确认单"] },
          ],
        },
        {
          id: "sw-3",
          title: "03 敏捷开发与联调",
          subtitle: "第 3–4 周 · 联合攻坚",
          color: "teal",
          column: "right",
          recommended: false,
          cards: [
            { id: "sc7", title: "研发团队：功能实现", color: "teal", tags: ["接入统一 AI 网关", "完成核心流程开发"] },
            { id: "sc8", title: "业务骨干：样本评测", color: "amber", tags: ["50+ 真实用例实测", "调优提示词准确率"] },
            { id: "sc9", title: "阶段产出物", color: "slate", tags: ["灰度试运行版本", "评测准确率报告"] },
          ],
        },
        {
          id: "sw-4",
          title: "04 验收推广与运营",
          subtitle: "第 5–6 周 · 运维保障",
          color: "emerald",
          column: "right",
          recommended: false,
          cards: [
            { id: "sc10", title: "运维团队：监控上线", color: "emerald", tags: ["接入延迟与额度监控", "配置告警与熔断"] },
            { id: "sc11", title: "全员推广：培训赋能", color: "blue", tags: ["地市实操培训宣贯", "按周复盘采纳率"] },
            { id: "sc12", title: "阶段产出物", color: "slate", tags: ["《项目验收报告》", "常态化运营周报"] },
          ],
        },
      ],
      footer: {
        enabled: true,
        badge: "协同机制",
        text: "建立「周例会对齐卡点 + 阶段交付物准入制」，避免需求返工，保障 6 周内从想法到一线可用。",
      },
    },
    {
      id: "comparison_matrix",
      name: "多方案选型对比矩阵图",
      shortName: "方案对比矩阵",
      badge: "三方案选型对比",
      layout: "matrix",
      theme: "keynote_dark",
      title: "AI 网关建设三套技术方案选型对比矩阵",
      subtitle: "从实施周期、可控程度、综合成本与演进弹性四个维度横向评估",
      showConnectors: false,
      leftSidebar: { enabled: false, title: "左栏", color: "blue", items: [] },
      rightSidebar: { enabled: false, title: "右栏", color: "teal", items: [] },
      layers: [
        {
          id: "mx-1",
          title: "方案 A：纯开源轻量自建",
          subtitle: "起步快 · 需补齐企业治理",
          color: "slate",
          recommended: false,
          column: "left",
          cards: [
            { id: "mc1", title: "架构模式", color: "slate", tags: ["开源网关组件直连", "独立脚本运维"] },
            { id: "mc2", title: "周期与投入", color: "sky", tags: ["上线快（约 2 周）", "初期采购成本低"] },
            { id: "mc3", title: "核心优势", color: "emerald", tags: ["无厂商绑定", "技术栈透明可控"] },
            { id: "mc4", title: "主要风险", color: "amber", tags: ["缺少多租户计费", "安全合规需二次开发"] },
          ],
        },
        {
          id: "mx-2",
          title: "方案 B：开源底座 + 政企增强",
          subtitle: "推荐方案 · 兼顾自主可控与交付效率",
          color: "blue",
          recommended: true,
          column: "left",
          cards: [
            { id: "mc5", title: "架构模式", color: "blue", tags: ["成熟开源内核 + 自研安全审计插件", "平滑对接内网 SSO"] },
            { id: "mc6", title: "周期与投入", color: "indigo", tags: ["4–6 周全量投产", "预算可控、性价比最优"] },
            { id: "mc7", title: "核心优势", color: "emerald", tags: ["核心能力自主掌握", "多模型秒级切换无锁定"] },
            { id: "mc8", title: "主要风险", color: "teal", tags: ["需明确内部运维接口人", "按季度同步上游版本"] },
          ],
        },
        {
          id: "mx-3",
          title: "方案 C：全托管商业套件",
          subtitle: "省人力 · 长期成本与绑定高",
          color: "indigo",
          recommended: false,
          column: "right",
          cards: [
            { id: "mc9", title: "架构模式", color: "indigo", tags: ["厂商闭源一体机/套件", "黑盒封装交付"] },
            { id: "mc10", title: "周期与投入", color: "amber", tags: ["商务采购周期长", "年度维保费用偏高"] },
            { id: "mc11", title: "核心优势", color: "sky", tags: ["开箱即用功能全", "厂商兜底售后"] },
            { id: "mc12", title: "主要风险", color: "crimson", tags: ["深度绑定单一生态", "定制化改造成本高"] },
          ],
        },
      ],
      footer: {
        enabled: true,
        badge: "推荐建议",
        text: "建议优先采用「方案 B（开源底座 + 政企安全增强）」，6 周内快速落地且长期掌握架构主动权。",
      },
    },
  ];

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function getAccent(colorKey, dark) {
    const pal = ACCENT_PALETTE[colorKey] || ACCENT_PALETTE.blue;
    return {
      main: pal.main,
      soft: dark ? pal.dark_soft : pal.soft,
      border: dark ? pal.dark_border : pal.border,
    };
  }

  function wrapText(text, maxWidthPx, fontSize, maxLines) {
    const s = String(text || "").trim();
    if (!s) return [];
    const cap = Math.max(4, maxWidthPx / Math.max(fontSize, 8));
    const lines = [];
    let cur = "";
    let units = 0;
    for (const ch of s) {
      const code = ch.charCodeAt(0);
      const u = code > 127 ? 1.02 : " .,;:!|il1".includes(ch) ? 0.38 : 0.58;
      if (units + u > cap && cur) {
        lines.push(cur);
        if (lines.length >= maxLines) {
          const last = lines[lines.length - 1];
          lines[lines.length - 1] = last.length > 1 ? last.slice(0, -1) + "…" : last;
          return lines;
        }
        cur = ch;
        units = u;
      } else {
        cur += ch;
        units += u;
      }
    }
    if (cur) lines.push(cur);
    return lines.slice(0, maxLines);
  }

  function buildSidebarGeom(side, x, y, w, h, sb, isDark) {
    const acc = getAccent(sb.color, isDark);
    const hdrH = 54;
    const items = Array.isArray(sb.items) ? sb.items.filter(Boolean) : [];
    const itemsGeom = [];
    if (items.length) {
      const pad = 12;
      const gap = 10;
      const availH = Math.max(80, h - hdrH - pad * 2);
      const itemH = Math.min(110, (availH - gap * Math.max(0, items.length - 1)) / items.length);
      items.forEach((text, idx) => {
        itemsGeom.push({
          x: x + pad,
          y: y + hdrH + pad + idx * (itemH + gap),
          w: w - pad * 2,
          h: itemH,
          text,
        });
      });
    }
    return { side, x, y, w, h, header_h: hdrH, title: sb.title || "", accent: acc, items: itemsGeom };
  }

  function layoutCardsHorizontal(cards, x, y, w, h, isDark) {
    if (!cards || !cards.length) return [];
    const n = cards.length;
    const gap = 12;
    const cw = (w - gap * Math.max(0, n - 1)) / n;
    return cards.map((c, idx) => ({
      id: c.id,
      x: x + idx * (cw + gap),
      y,
      w: cw,
      h: Math.max(48, h),
      title: c.title || "",
      tags: Array.isArray(c.tags) ? c.tags : [],
      accent: getAccent(c.color || "blue", isDark),
    }));
  }

  function layoutCardsVertical(cards, x, y, w, h, isDark) {
    if (!cards || !cards.length) return [];
    const n = cards.length;
    const gap = 12;
    const ch = (h - gap * Math.max(0, n - 1)) / n;
    return cards.map((c, idx) => ({
      id: c.id,
      x,
      y: y + idx * (ch + gap),
      w: Math.max(80, w),
      h: Math.max(44, ch),
      title: c.title || "",
      tags: Array.isArray(c.tags) ? c.tags : [],
      accent: getAccent(c.color || "blue", isDark),
    }));
  }

  function computeLayout(d) {
    const theme = THEMES[d.theme] || THEMES.enterprise_blue;
    const isDark = Boolean(theme.dark);
    const layout = d.layout || "layered";

    const marginX = 36;
    const headerY = 22;
    const headerH = 84;
    const footerEnabled = Boolean(d.footer && d.footer.enabled && String(d.footer.text || "").trim());
    const footerH = 56;
    const footerY = CANVAS_H - 22 - footerH;

    const mainY = headerY + headerH + 18;
    const mainBottom = footerEnabled ? footerY - 16 : CANVAS_H - 24;
    const mainH = Math.max(200, mainBottom - mainY);

    const leftSbOn = Boolean(d.leftSidebar && d.leftSidebar.enabled);
    const rightSbOn = Boolean(d.rightSidebar && d.rightSidebar.enabled);
    const sbW = 186;
    const sbGap = 16;

    const centerX = marginX + (leftSbOn ? sbW + sbGap : 0);
    const centerRight = CANVAS_W - marginX - (rightSbOn ? sbW + sbGap : 0);
    const centerW = Math.max(400, centerRight - centerX);

    const sidebars = [];
    if (leftSbOn) {
      sidebars.push(buildSidebarGeom("left", marginX, mainY, sbW, mainH, d.leftSidebar, isDark));
    }
    if (rightSbOn) {
      sidebars.push(buildSidebarGeom("right", CANVAS_W - marginX - sbW, mainY, sbW, mainH, d.rightSidebar, isDark));
    }

    const layers = Array.isArray(d.layers) && d.layers.length ? d.layers : TEMPLATES[0].layers;
    const layersGeom = [];
    const connectors = [];

    if (layout === "layered") {
      const n = layers.length;
      const gapY = d.showConnectors ? 22 : 14;
      const lyrH = (mainH - gapY * Math.max(0, n - 1)) / Math.max(1, n);
      const labelW = 188;
      layers.forEach((lyr, idx) => {
        const ly = mainY + idx * (lyrH + gapY);
        const acc = getAccent(lyr.color, isDark);
        const cardsGeom = layoutCardsHorizontal(
          lyr.cards,
          centerX + labelW + 14,
          ly + 12,
          centerW - labelW - 26,
          lyrH - 24,
          isDark
        );
        layersGeom.push({
          id: lyr.id,
          index: idx,
          mode: "layered",
          x: centerX,
          y: ly,
          w: centerW,
          h: lyrH,
          label_box: { x: centerX + 10, y: ly + 10, w: labelW - 10, h: lyrH - 20 },
          title: lyr.title,
          subtitle: lyr.subtitle || "",
          accent: acc,
          recommended: false,
          cards: cardsGeom,
        });
        if (d.showConnectors && idx < n - 1) {
          connectors.push({
            dir: "down",
            cx: centerX + labelW + (centerW - labelW) / 2,
            cy: ly + lyrH + gapY / 2,
            color: theme.connector,
          });
        }
      });
    } else if (layout === "dual_column") {
      let leftLayers = layers.filter((l) => l.column !== "right");
      let rightLayers = layers.filter((l) => l.column === "right");
      if (!leftLayers.length || !rightLayers.length) {
        const mid = Math.max(1, Math.ceil(layers.length / 2));
        leftLayers = layers.slice(0, mid);
        rightLayers = layers.slice(mid);
      }
      const colGap = d.showConnectors ? 34 : 20;
      const colW = rightLayers.length ? (centerW - colGap) / 2 : centerW;
      const cols = [[centerX, leftLayers]];
      if (rightLayers.length) cols.push([centerX + colW + colGap, rightLayers]);

      let gIdx = 0;
      cols.forEach(([colX, items]) => {
        const n = items.length;
        const gapY = 16;
        const lyrH = (mainH - gapY * Math.max(0, n - 1)) / Math.max(1, n);
        const hdrH = 46;
        items.forEach((lyr, idx) => {
          const ly = mainY + idx * (lyrH + gapY);
          const acc = getAccent(lyr.color, isDark);
          const cardsGeom = layoutCardsHorizontal(
            lyr.cards,
            colX + 14,
            ly + hdrH + 12,
            colW - 28,
            lyrH - hdrH - 24,
            isDark
          );
          layersGeom.push({
            id: lyr.id,
            index: gIdx++,
            mode: "dual_column",
            x: colX,
            y: ly,
            w: colW,
            h: lyrH,
            header_box: { x: colX, y: ly, w: colW, h: hdrH },
            title: lyr.title,
            subtitle: lyr.subtitle || "",
            accent: acc,
            recommended: Boolean(lyr.recommended),
            cards: cardsGeom,
          });
        });
      });

      if (d.showConnectors && cols.length === 2) {
        const midX = centerX + colW + colGap / 2;
        [0.33, 0.67].forEach((frac) => {
          connectors.push({ dir: "bi", cx: midX, cy: mainY + mainH * frac, color: theme.connector });
        });
      }
    } else {
      const n = layers.length;
      const gapX = layout === "swimlane" && d.showConnectors ? 32 : 18;
      const colW = (centerW - gapX * Math.max(0, n - 1)) / Math.max(1, n);
      const hdrH = 68;
      layers.forEach((lyr, idx) => {
        const lx = centerX + idx * (colW + gapX);
        const acc = getAccent(lyr.color, isDark);
        const cardsGeom = layoutCardsVertical(
          lyr.cards,
          lx + 14,
          mainY + hdrH + 14,
          colW - 28,
          mainH - hdrH - 28,
          isDark
        );
        layersGeom.push({
          id: lyr.id,
          index: idx,
          mode: layout,
          x: lx,
          y: mainY,
          w: colW,
          h: mainH,
          header_box: { x: lx, y: mainY, w: colW, h: hdrH },
          title: lyr.title,
          subtitle: lyr.subtitle || "",
          accent: acc,
          recommended: Boolean(lyr.recommended),
          cards: cardsGeom,
        });
        if (layout === "swimlane" && d.showConnectors && idx < n - 1) {
          connectors.push({
            dir: "right",
            cx: lx + colW + gapX / 2,
            cy: mainY + hdrH / 2,
            color: theme.connector,
          });
        }
      });
    }

    return {
      theme,
      header: {
        x: marginX,
        y: headerY,
        w: CANVAS_W - marginX * 2,
        h: headerH,
        title: d.title || "",
        subtitle: d.subtitle || "",
        badge: d.badge || "",
      },
      sidebars,
      layers: layersGeom,
      connectors,
      footer: {
        enabled: footerEnabled,
        x: marginX,
        y: footerY,
        w: CANVAS_W - marginX * 2,
        h: footerH,
        badge: (d.footer && d.footer.badge) || "核心结论",
        text: (d.footer && d.footer.text) || "",
      },
    };
  }

  function renderDiagramSvg(diagram, options) {
    const opts = options || {};
    const includeXmlns = Boolean(opts.standalone);
    const g = computeLayout(diagram);
    const t = g.theme;
    const nsAttr = includeXmlns ? ` xmlns="${SVG_NS}"` : "";

    const parts = [
      `<svg${nsAttr} viewBox="0 0 ${CANVAS_W} ${CANVAS_H}" width="${CANVAS_W}" height="${CANVAS_H}" font-family='${SYSTEM_FONT_STACK}'>`,
      `  <rect x="0" y="0" width="${CANVAS_W}" height="${CANVAS_H}" fill="${t.bg}"/>`,
    ];

    // Header
    const h = g.header;
    parts.push(`  <g data-section="header" class="svg-clickable">`);
    parts.push(`    <rect x="${h.x.toFixed(1)}" y="${h.y.toFixed(1)}" width="${h.w.toFixed(1)}" height="${h.h.toFixed(1)}" rx="12" fill="${t.header_bg}"/>`);
    parts.push(`    <rect x="${h.x.toFixed(1)}" y="${h.y.toFixed(1)}" width="8" height="${h.h.toFixed(1)}" rx="4" fill="${t.header_accent}"/>`);
    parts.push(`    <text x="${(h.x + 28).toFixed(1)}" y="${(h.y + 38).toFixed(1)}" font-size="27" font-weight="700" fill="${t.header_title}">${esc(h.title)}</text>`);
    if (h.subtitle) {
      parts.push(`    <text x="${(h.x + 28).toFixed(1)}" y="${(h.y + 66).toFixed(1)}" font-size="14.5" fill="${t.header_sub}">${esc(h.subtitle)}</text>`);
    }
    if (h.badge) {
      const pillW = Math.min(220, Math.max(120, h.badge.length * 15 + 36));
      const pillX = h.x + h.w - pillW - 20;
      const pillY = h.y + (h.h - 34) / 2;
      parts.push(`    <rect x="${pillX.toFixed(1)}" y="${pillY.toFixed(1)}" width="${pillW.toFixed(1)}" height="34" rx="17" fill="${t.header_pill_bg}"/>`);
      parts.push(`    <text x="${(pillX + pillW / 2).toFixed(1)}" y="${(pillY + 22).toFixed(1)}" text-anchor="middle" font-size="13.5" font-weight="600" fill="${t.header_pill_text}">${esc(h.badge)}</text>`);
    }
    parts.push(`  </g>`);

    // Sidebars
    for (const sb of g.sidebars) {
      const acc = sb.accent;
      parts.push(`  <g data-section="sidebar-${sb.side}" class="svg-clickable">`);
      parts.push(`    <rect x="${sb.x.toFixed(1)}" y="${sb.y.toFixed(1)}" width="${sb.w.toFixed(1)}" height="${sb.h.toFixed(1)}" rx="12" fill="${acc.soft}" stroke="${acc.border}" stroke-width="1.5"/>`);
      parts.push(`    <rect x="${sb.x.toFixed(1)}" y="${sb.y.toFixed(1)}" width="${sb.w.toFixed(1)}" height="${sb.header_h.toFixed(1)}" rx="12" fill="${acc.main}"/>`);
      const sbLines = wrapText(sb.title, sb.w - 18, 14.5, 2);
      const baseTy = sb.y + (sbLines.length === 1 ? 32 : 23);
      sbLines.forEach((line, li) => {
        parts.push(`    <text x="${(sb.x + sb.w / 2).toFixed(1)}" y="${(baseTy + li * 19).toFixed(1)}" text-anchor="middle" font-size="14.5" font-weight="700" fill="#FFFFFF">${esc(line)}</text>`);
      });
      for (const it of sb.items) {
        parts.push(`    <rect x="${it.x.toFixed(1)}" y="${it.y.toFixed(1)}" width="${it.w.toFixed(1)}" height="${it.h.toFixed(1)}" rx="8" fill="${t.layer_bg}" stroke="${acc.border}" stroke-width="1"/>`);
        const ilines = wrapText(it.text, it.w - 20, 13, 3);
        const startY = it.y + (it.h - ilines.length * 18) / 2 + 13.5;
        ilines.forEach((line, li) => {
          parts.push(`    <text x="${(it.x + it.w / 2).toFixed(1)}" y="${(startY + li * 18).toFixed(1)}" text-anchor="middle" font-size="13" font-weight="500" fill="${t.text_primary}">${esc(line)}</text>`);
        });
      }
      parts.push(`  </g>`);
    }

    // Layers
    for (const lyr of g.layers) {
      const acc = lyr.accent;
      const rec = Boolean(lyr.recommended);
      const strokeCol = rec ? acc.main : t.layer_border;
      const strokeW = rec ? "2.5" : "1.5";
      parts.push(`  <g data-layer-id="${esc(lyr.id)}" class="svg-clickable">`);
      parts.push(`    <rect x="${lyr.x.toFixed(1)}" y="${lyr.y.toFixed(1)}" width="${lyr.w.toFixed(1)}" height="${lyr.h.toFixed(1)}" rx="12" fill="${t.layer_bg}" stroke="${strokeCol}" stroke-width="${strokeW}"/>`);

      if (lyr.mode === "layered") {
        const lb = lyr.label_box;
        parts.push(`    <rect x="${lb.x.toFixed(1)}" y="${lb.y.toFixed(1)}" width="${lb.w.toFixed(1)}" height="${lb.h.toFixed(1)}" rx="9" fill="${acc.main}"/>`);
        const tlines = wrapText(lyr.title, lb.w - 18, 16, 2);
        const hasSub = Boolean(lyr.subtitle);
        const blockH = tlines.length * 21 + (hasSub ? 18 : 0);
        const ty = lb.y + (lb.h - blockH) / 2 + 16;
        tlines.forEach((line, li) => {
          parts.push(`    <text x="${(lb.x + lb.w / 2).toFixed(1)}" y="${(ty + li * 21).toFixed(1)}" text-anchor="middle" font-size="16" font-weight="700" fill="#FFFFFF">${esc(line)}</text>`);
        });
        if (hasSub) {
          const subLine = wrapText(lyr.subtitle, lb.w - 16, 11.5, 1)[0] || "";
          parts.push(`    <text x="${(lb.x + lb.w / 2).toFixed(1)}" y="${(ty + tlines.length * 21 + 2).toFixed(1)}" text-anchor="middle" font-size="11.5" fill="#E2E8F0">${esc(subLine)}</text>`);
        }
      } else {
        const hb = lyr.header_box;
        parts.push(`    <rect x="${hb.x.toFixed(1)}" y="${hb.y.toFixed(1)}" width="${hb.w.toFixed(1)}" height="${hb.h.toFixed(1)}" rx="12" fill="${acc.main}"/>`);
        if (lyr.mode === "dual_column") {
          parts.push(`    <text x="${(hb.x + 16).toFixed(1)}" y="${(hb.y + 29).toFixed(1)}" font-size="16" font-weight="700" fill="#FFFFFF">${esc(lyr.title)}</text>`);
          if (lyr.subtitle) {
            parts.push(`    <text x="${(hb.x + hb.w - 16).toFixed(1)}" y="${(hb.y + 28).toFixed(1)}" text-anchor="end" font-size="12" fill="#E2E8F0">${esc(lyr.subtitle)}</text>`);
          }
        } else {
          parts.push(`    <text x="${(hb.x + hb.w / 2).toFixed(1)}" y="${(hb.y + 29).toFixed(1)}" text-anchor="middle" font-size="16.5" font-weight="700" fill="#FFFFFF">${esc(lyr.title)}</text>`);
          if (lyr.subtitle) {
            parts.push(`    <text x="${(hb.x + hb.w / 2).toFixed(1)}" y="${(hb.y + 52).toFixed(1)}" text-anchor="middle" font-size="12.5" fill="#E2E8F0">${esc(lyr.subtitle)}</text>`);
          }
          if (rec) {
            parts.push(`    <rect x="${(hb.x + hb.w - 76).toFixed(1)}" y="${(hb.y + 8).toFixed(1)}" width="66" height="22" rx="11" fill="#FDE047"/>`);
            parts.push(`    <text x="${(hb.x + hb.w - 43).toFixed(1)}" y="${(hb.y + 23).toFixed(1)}" text-anchor="middle" font-size="11" font-weight="700" fill="#0F172A">推荐</text>`);
          }
        }
      }

      for (const c of lyr.cards) {
        const cacc = c.accent;
        parts.push(`    <g data-card-id="${esc(c.id)}">`);
        parts.push(`      <rect x="${c.x.toFixed(1)}" y="${c.y.toFixed(1)}" width="${c.w.toFixed(1)}" height="${c.h.toFixed(1)}" rx="9" fill="${cacc.soft}" stroke="${cacc.border}" stroke-width="1.2"/>`);
        parts.push(`      <rect x="${c.x.toFixed(1)}" y="${c.y.toFixed(1)}" width="5" height="${c.h.toFixed(1)}" rx="2.5" fill="${cacc.main}"/>`);
        const ctitle = (wrapText(c.title, c.w - 26, 14.5, 1)[0]) || "";
        const titleY = c.y + (c.h >= 96 ? 24 : 21);
        parts.push(`      <text x="${(c.x + 16).toFixed(1)}" y="${titleY.toFixed(1)}" font-size="14.5" font-weight="700" fill="${t.text_primary}">${esc(ctitle)}</text>`);
        const tags = c.tags || [];
        if (tags.length) {
          const availH = c.h - (titleY - c.y) - 10;
          const maxTags = Math.max(1, Math.min(tags.length, Math.floor(availH / 19)));
          const lineGap = Math.min(21, Math.max(17.5, availH / Math.max(1, maxTags)));
          tags.slice(0, maxTags).forEach((tag, ti) => {
            const tagTxt = wrapText(`• ${tag}`, c.w - 26, 12.5, 1)[0] || "";
            parts.push(`      <text x="${(c.x + 16).toFixed(1)}" y="${(titleY + 21 + ti * lineGap).toFixed(1)}" font-size="12.5" fill="${t.text_secondary}">${esc(tagTxt)}</text>`);
          });
        }
        parts.push(`    </g>`);
      }
      parts.push(`  </g>`);
    }

    // Connectors
    for (const conn of g.connectors) {
      const { cx, cy, color } = conn;
      if (conn.dir === "down") {
        parts.push(`  <polygon points="${(cx - 9).toFixed(1)},${(cy - 5).toFixed(1)} ${(cx + 9).toFixed(1)},${(cy - 5).toFixed(1)} ${cx.toFixed(1)},${(cy + 6).toFixed(1)}" fill="${color}"/>`);
      } else if (conn.dir === "right") {
        parts.push(`  <polygon points="${(cx - 6).toFixed(1)},${(cy - 10).toFixed(1)} ${(cx + 8).toFixed(1)},${cy.toFixed(1)} ${(cx - 6).toFixed(1)},${(cy + 10).toFixed(1)}" fill="${color}"/>`);
      } else {
        parts.push(`  <polygon points="${(cx - 10).toFixed(1)},${cy.toFixed(1)} ${(cx - 2).toFixed(1)},${(cy - 7).toFixed(1)} ${(cx - 2).toFixed(1)},${(cy + 7).toFixed(1)}" fill="${color}"/>`);
        parts.push(`  <polygon points="${(cx + 10).toFixed(1)},${cy.toFixed(1)} ${(cx + 2).toFixed(1)},${(cy - 7).toFixed(1)} ${(cx + 2).toFixed(1)},${(cy + 7).toFixed(1)}" fill="${color}"/>`);
      }
    }

    // Footer
    const f = g.footer;
    if (f.enabled) {
      parts.push(`  <g data-section="footer" class="svg-clickable">`);
      parts.push(`    <rect x="${f.x.toFixed(1)}" y="${f.y.toFixed(1)}" width="${f.w.toFixed(1)}" height="${f.h.toFixed(1)}" rx="10" fill="${t.footer_bg}" stroke="${t.layer_border}" stroke-width="1"/>`);
      const badgeW = 118;
      parts.push(`    <rect x="${(f.x + 12).toFixed(1)}" y="${(f.y + 11).toFixed(1)}" width="${badgeW}" height="${(f.h - 22).toFixed(1)}" rx="7" fill="${t.footer_badge_bg}"/>`);
      parts.push(`    <text x="${(f.x + 12 + badgeW / 2).toFixed(1)}" y="${(f.y + f.h / 2 + 5).toFixed(1)}" text-anchor="middle" font-size="14" font-weight="700" fill="${t.footer_badge_text}">${esc(f.badge)}</text>`);
      const ftxt = wrapText(f.text, f.w - badgeW - 48, 15, 1)[0] || "";
      parts.push(`    <text x="${(f.x + badgeW + 28).toFixed(1)}" y="${(f.y + f.h / 2 + 5.5).toFixed(1)}" font-size="15" font-weight="600" fill="${t.footer_text}">${esc(ftxt)}</text>`);
      parts.push(`  </g>`);
    }

    parts.push(`</svg>`);
    return parts.join("\n");
  }

  global.ArchStudioCore = {
    CANVAS_W,
    CANVAS_H,
    ACCENT_PALETTE,
    THEMES,
    TEMPLATES,
    computeLayout,
    renderDiagramSvg,
  };
})(window);
