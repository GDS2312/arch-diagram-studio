#!/usr/bin/env python3
"""Core diagram model, 3 enterprise themes, 4 preloaded templates, layout geometry, and pure SVG renderer.

Strict constraints:
- 100% system fonts ONLY (zero external fonts, zero CDN URLs)
- Flat, aligned, executive-ready geometry (1600 x 900 canonical 16:9 stage)
- Zero company secrets in templates (100% safe for public GitHub Pages)
"""

from __future__ import annotations

import copy
import html as html_lib
import math
import re
from typing import Any, Dict, List, Tuple

CANVAS_W = 1600.0
CANVAS_H = 900.0
SYSTEM_FONT_STACK = '-apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif'

# Curated flat badge/card color palette (clean enterprise tones)
ACCENT_PALETTE: Dict[str, Dict[str, str]] = {
    "navy": {"main": "#1E3A8A", "soft": "#EFF6FF", "border": "#BFDBFE", "dark_soft": "#172554", "dark_border": "#1D4ED8"},
    "blue": {"main": "#2563EB", "soft": "#EFF6FF", "border": "#93C5FD", "dark_soft": "#172554", "dark_border": "#3B82F6"},
    "sky": {"main": "#0284C7", "soft": "#F0F9FF", "border": "#BAE6FD", "dark_soft": "#0C2D48", "dark_border": "#38BDF8"},
    "teal": {"main": "#0D9488", "soft": "#F0FDFA", "border": "#99F6E4", "dark_soft": "#113635", "dark_border": "#2DD4BF"},
    "emerald": {"main": "#059669", "soft": "#ECFDF5", "border": "#A7F3D0", "dark_soft": "#0B3529", "dark_border": "#34D399"},
    "indigo": {"main": "#4F46E5", "soft": "#EEF2FF", "border": "#C7D2FE", "dark_soft": "#1E1B4B", "dark_border": "#818CF8"},
    "amber": {"main": "#D97706", "soft": "#FFFBEB", "border": "#FDE68A", "dark_soft": "#3B260A", "dark_border": "#FBBF24"},
    "crimson": {"main": "#C8102E", "soft": "#FFF1F2", "border": "#FECDD3", "dark_soft": "#450A15", "dark_border": "#FB7185"},
    "slate": {"main": "#475569", "soft": "#F8FAFC", "border": "#CBD5E1", "dark_soft": "#1E293B", "dark_border": "#64748B"},
}

THEMES: Dict[str, Dict[str, Any]] = {
    "enterprise_blue": {
        "id": "enterprise_blue",
        "name": "政企深蓝分层",
        "desc": "经典政企汇报蓝白分层风格，适合方案汇报与评审立项",
        "dark": False,
        "bg": "#F8FAFC",
        "header_bg": "#0F3D8C",
        "header_accent": "#38BDF8",
        "header_title": "#FFFFFF",
        "header_sub": "#DBEAFE",
        "header_pill_bg": "#1D4ED8",
        "header_pill_text": "#FFFFFF",
        "layer_bg": "#FFFFFF",
        "layer_border": "#CBD5E1",
        "card_bg": "#F8FAFC",
        "card_border": "#CBD5E1",
        "text_primary": "#0F172A",
        "text_secondary": "#334155",
        "text_muted": "#64748B",
        "sidebar_bg": "#EFF6FF",
        "sidebar_border": "#93C5FD",
        "connector": "#2563EB",
        "footer_bg": "#0F295C",
        "footer_badge_bg": "#2563EB",
        "footer_badge_text": "#FFFFFF",
        "footer_text": "#F8FAFC",
    },
    "telecom_red": {
        "id": "telecom_red",
        "name": "中国电信红白汇报",
        "desc": "电信红白标准汇报配色，红头醒目、层级清晰、直接入 PPT",
        "dark": False,
        "bg": "#FFFFFF",
        "header_bg": "#C8102E",
        "header_accent": "#FDE047",
        "header_title": "#FFFFFF",
        "header_sub": "#FFE4E6",
        "header_pill_bg": "#9F1239",
        "header_pill_text": "#FFFFFF",
        "layer_bg": "#FAFAFA",
        "layer_border": "#E2E8F0",
        "card_bg": "#FFFFFF",
        "card_border": "#CBD5E1",
        "text_primary": "#111827",
        "text_secondary": "#374151",
        "text_muted": "#6B7280",
        "sidebar_bg": "#FFF1F2",
        "sidebar_border": "#FDA4AF",
        "connector": "#C8102E",
        "footer_bg": "#FFF1F2",
        "footer_badge_bg": "#C8102E",
        "footer_badge_text": "#FFFFFF",
        "footer_text": "#111827",
    },
    "keynote_dark": {
        "id": "keynote_dark",
        "name": "发布会暗夜大屏",
        "desc": "深曜石科技底色配高对比青靛亮色，适合大屏演示与发布会",
        "dark": True,
        "bg": "#0B1120",
        "header_bg": "#111C33",
        "header_accent": "#38BDF8",
        "header_title": "#F8FAFC",
        "header_sub": "#94A3B8",
        "header_pill_bg": "#1D4ED8",
        "header_pill_text": "#E0F2FE",
        "layer_bg": "#111827",
        "layer_border": "#1F2937",
        "card_bg": "#162033",
        "card_border": "#293750",
        "text_primary": "#F1F5F9",
        "text_secondary": "#CBD5E1",
        "text_muted": "#94A3B8",
        "sidebar_bg": "#111C33",
        "sidebar_border": "#1E3A8A",
        "connector": "#38BDF8",
        "footer_bg": "#111C33",
        "footer_badge_bg": "#0284C7",
        "footer_badge_text": "#FFFFFF",
        "footer_text": "#E2E8F0",
    },
}

TEMPLATES: List[Dict[str, Any]] = [
    {
        "id": "ai_gateway_layered",
        "name": "AI 网关与智能体分层平台架构",
        "badge": "总体架构视图",
        "layout": "layered",
        "theme": "enterprise_blue",
        "title": "企业级 AI 网关与智能体平台总体架构",
        "subtitle": "统一模型接入、业务编排、安全合规与运维计量四层解耦",
        "showConnectors": True,
        "leftSidebar": {
            "enabled": True,
            "title": "安全认证与合规护航",
            "color": "crimson",
            "items": [
                "统一身份认证 (SSO / OAuth2)",
                "敏感词与隐私数据脱敏拦截",
                "分级分权与租户隔离策略",
                "调用内容留痕与合规审计",
            ],
        },
        "rightSidebar": {
            "enabled": True,
            "title": "运维监控与计量治理",
            "color": "teal",
            "items": [
                "Token 额度配额与成本分摊",
                "全链路延迟与错误率告警",
                "多模型健康探针与自动熔断",
                "提示词版本灰度与效果评测",
            ],
        },
        "layers": [
            {
                "id": "layer-1",
                "title": "场景应用层",
                "subtitle": "面向一线与管理场景",
                "color": "blue",
                "column": "left",
                "cards": [
                    {"id": "c11", "title": "智能客服与知识问答", "color": "blue", "tags": ["多轮问答", "工单辅助", "话术推荐"]},
                    {"id": "c12", "title": "汇报材料与公文助手", "color": "indigo", "tags": ["大纲生成", "排版校验", "纪要提炼"]},
                    {"id": "c13", "title": "研发代码与运维助手", "color": "sky", "tags": ["故障定位", "脚本审查", "日志分析"]},
                ],
            },
            {
                "id": "layer-2",
                "title": "智能体编排层",
                "subtitle": "流程编排与工具调用",
                "color": "indigo",
                "column": "left",
                "cards": [
                    {"id": "c21", "title": "工作流编排引擎", "color": "indigo", "tags": ["节点编排", "人工确认", "失败重试"]},
                    {"id": "c22", "title": "标准工具协议 (MCP)", "color": "blue", "tags": ["统一接口", "沙箱执行", "权限校验"]},
                    {"id": "c23", "title": "企业知识库检索 (RAG)", "color": "teal", "tags": ["文档切片", "混合检索", "来源溯源"]},
                ],
            },
            {
                "id": "layer-3",
                "title": "AI 统一网关层",
                "subtitle": "路由、限流与协议适配",
                "color": "navy",
                "column": "right",
                "cards": [
                    {"id": "c31", "title": "OpenAI 兼容协议适配", "color": "navy", "tags": ["统一 SDK", "流式转发", "格式转换"]},
                    {"id": "c32", "title": "智能路由与故障切换", "color": "sky", "tags": ["按任务分流", "主备切换", "语义缓存"]},
                    {"id": "c33", "title": "并发限流与配额管控", "color": "amber", "tags": ["租户限速", "预算熔断", "高峰削峰"]},
                ],
            },
            {
                "id": "layer-4",
                "title": "模型与算力底座",
                "subtitle": "多元异构模型供给",
                "color": "slate",
                "column": "right",
                "cards": [
                    {"id": "c41", "title": "私有化开源大模型", "color": "slate", "tags": ["内网部署", "低延迟推理", "数据不出域"]},
                    {"id": "c42", "title": "云端旗舰推理模型", "color": "blue", "tags": ["复杂推理", "长文本分析", "多模态理解"]},
                    {"id": "c43", "title": "异构算力调度池", "color": "emerald", "tags": ["弹性扩缩容", "显存优化", "多机集群"]},
                ],
            },
        ],
        "footer": {
            "enabled": True,
            "badge": "核心结论",
            "text": "通过统一 AI 网关收口模型调用，实现「应用可复用、模型可替换、安全可审计、成本可核算」的集约化建设目标。",
        },
    },
    {
        "id": "security_dual_column",
        "name": "安全防护与权限治理双栏框架",
        "badge": "双栏治理框架",
        "layout": "dual_column",
        "theme": "telecom_red",
        "title": "政企 AI 安全防护与分级权限治理双栏框架",
        "subtitle": "左栏抓「技术主动拦截」，右栏抓「制度分级授权」，形成双轮闭环",
        "showConnectors": True,
        "leftSidebar": {"enabled": False, "title": "护航栏", "color": "crimson", "items": ["统一审计"]},
        "rightSidebar": {"enabled": False, "title": "监控栏", "color": "blue", "items": ["实时告警"]},
        "layers": [
            {
                "id": "dl-1",
                "title": "接入边界与数据防泄漏",
                "subtitle": "技术防护 · 第一道防线",
                "color": "crimson",
                "column": "left",
                "cards": [
                    {"id": "dc1", "title": "敏感信息自动脱敏", "color": "crimson", "tags": ["手机号/证件号识别", "涉密词阻断", "上传前扫描"]},
                    {"id": "dc2", "title": "提示词注入攻击防护", "color": "amber", "tags": ["越狱指令拦截", "输出合规校验", "高危动作拦截"]},
                ],
            },
            {
                "id": "dl-2",
                "title": "模型隔离与链路加密",
                "subtitle": "技术防护 · 第二道防线",
                "color": "navy",
                "column": "left",
                "cards": [
                    {"id": "dc3", "title": "内外网分区部署", "color": "navy", "tags": ["生产数据不出域", "专用加密通道", "零明文落盘"]},
                    {"id": "dc4", "title": "全链路留痕溯源", "color": "blue", "tags": ["请求日志归档", "异常调用告警", "水印追踪"]},
                ],
            },
            {
                "id": "dr-1",
                "title": "角色分级与最小权限授权",
                "subtitle": "权限治理 · 管住人与权限",
                "color": "blue",
                "column": "right",
                "cards": [
                    {"id": "dc5", "title": "三类账号分层授权", "color": "blue", "tags": ["普通员工只读", "业务骨干可编排", "管理员独立审批"]},
                    {"id": "dc6", "title": "知识库文档级权限", "color": "indigo", "tags": ["按部门可见", "密级标签继承", "离职自动回收"]},
                ],
            },
            {
                "id": "dr-2",
                "title": "常态化合规评测与应急响应",
                "subtitle": "权限治理 · 管住持续运营",
                "color": "emerald",
                "column": "right",
                "cards": [
                    {"id": "dc7", "title": "上线前红队安全评测", "color": "emerald", "tags": ["百项对抗用例", "合规基线打分", "未达标不上线"]},
                    {"id": "dc8", "title": "分钟级熔断与应急回滚", "color": "teal", "tags": ["一键切降级模型", "黑名单实时生效", "季度演练复盘"]},
                ],
            },
        ],
        "footer": {
            "enabled": True,
            "badge": "治理原则",
            "text": "坚持「最小权限、数据分类、全程可审、一键熔断」，确保大模型能力安全可控地赋能一线业务。",
        },
    },
    {
        "id": "collab_swimlane",
        "name": "业务流程与跨部门协同泳道图",
        "badge": "四阶段协同流程",
        "layout": "swimlane",
        "theme": "enterprise_blue",
        "title": "AI 场景立项落地与跨部门协同四阶段泳道图",
        "subtitle": "明确业务、研发、安全与运维四方交接物，压缩端到端上线周期至 6 周",
        "showConnectors": True,
        "leftSidebar": {"enabled": False, "title": "左栏", "color": "blue", "items": []},
        "rightSidebar": {"enabled": False, "title": "右栏", "color": "teal", "items": []},
        "layers": [
            {
                "id": "sw-1",
                "title": "01 需求梳理与立项",
                "subtitle": "第 1 周 · 业务牵头",
                "color": "blue",
                "column": "left",
                "cards": [
                    {"id": "sc1", "title": "业务部门：痛点定义", "color": "blue", "tags": ["梳理高频场景", "明确量化提效目标"]},
                    {"id": "sc2", "title": "项目管理：价值评估", "color": "indigo", "tags": ["排定优先级清单", "确认试点范围"]},
                    {"id": "sc3", "title": "阶段产出物", "color": "slate", "tags": ["《场景需求说明书》", "验收 KPI 基线"]},
                ],
            },
            {
                "id": "sw-2",
                "title": "02 方案设计与评审",
                "subtitle": "第 2 周 · 架构与安全",
                "color": "indigo",
                "column": "left",
                "cards": [
                    {"id": "sc4", "title": "研发团队：技术选型", "color": "indigo", "tags": ["确定模型与接口", "设计知识库切片"]},
                    {"id": "sc5", "title": "安全部门：合规审查", "color": "crimson", "tags": ["数据脱敏方案评审", "接口权限边界核定"]},
                    {"id": "sc6", "title": "阶段产出物", "color": "slate", "tags": ["《总体架构设计书》", "安全评审确认单"]},
                ],
            },
            {
                "id": "sw-3",
                "title": "03 敏捷开发与联调",
                "subtitle": "第 3–4 周 · 联合攻坚",
                "color": "teal",
                "column": "right",
                "cards": [
                    {"id": "sc7", "title": "研发团队：功能实现", "color": "teal", "tags": ["接入统一 AI 网关", "完成核心流程开发"]},
                    {"id": "sc8", "title": "业务骨干：样本评测", "color": "amber", "tags": ["50+ 真实用例实测", "调优提示词准确率"]},
                    {"id": "sc9", "title": "阶段产出物", "color": "slate", "tags": ["灰度试运行版本", "评测准确率报告"]},
                ],
            },
            {
                "id": "sw-4",
                "title": "04 验收推广与运营",
                "subtitle": "第 5–6 周 · 运维保障",
                "color": "emerald",
                "column": "right",
                "cards": [
                    {"id": "sc10", "title": "运维团队：监控上线", "color": "emerald", "tags": ["接入延迟与额度监控", "配置告警与熔断"]},
                    {"id": "sc11", "title": "全员推广：培训赋能", "color": "blue", "tags": ["地市实操培训宣贯", "按周复盘采纳率"]},
                    {"id": "sc12", "title": "阶段产出物", "color": "slate", "tags": ["《项目验收报告》", "常态化运营周报"]},
                ],
            },
        ],
        "footer": {
            "enabled": True,
            "badge": "协同机制",
            "text": "建立「周例会对齐卡点 + 阶段交付物准入制」，避免需求返工，保障 6 周内从想法到一线可用。",
        },
    },
    {
        "id": "comparison_matrix",
        "name": "多方案选型对比矩阵图",
        "badge": "三方案选型对比",
        "layout": "matrix",
        "theme": "keynote_dark",
        "title": "AI 网关建设三套技术方案选型对比矩阵",
        "subtitle": "从实施周期、可控程度、综合成本与演进弹性四个维度横向评估",
        "showConnectors": False,
        "leftSidebar": {"enabled": False, "title": "左栏", "color": "blue", "items": []},
        "rightSidebar": {"enabled": False, "title": "右栏", "color": "teal", "items": []},
        "layers": [
            {
                "id": "mx-1",
                "title": "方案 A：纯开源轻量自建",
                "subtitle": "起步快 · 需补齐企业治理",
                "color": "slate",
                "recommended": False,
                "column": "left",
                "cards": [
                    {"id": "mc1", "title": "架构模式", "color": "slate", "tags": ["开源网关组件直连", "独立脚本运维"]},
                    {"id": "mc2", "title": "周期与投入", "color": "sky", "tags": ["上线快（约 2 周）", "初期采购成本低"]},
                    {"id": "mc3", "title": "核心优势", "color": "emerald", "tags": ["无厂商绑定", "技术栈透明可控"]},
                    {"id": "mc4", "title": "主要风险", "color": "amber", "tags": ["缺少多租户计费", "安全合规需二次开发"]},
                ],
            },
            {
                "id": "mx-2",
                "title": "方案 B：开源底座 + 政企增强",
                "subtitle": "推荐方案 · 兼顾自主可控与交付效率",
                "color": "blue",
                "recommended": True,
                "column": "left",
                "cards": [
                    {"id": "mc5", "title": "架构模式", "color": "blue", "tags": ["成熟开源内核 + 自研安全审计插件", "平滑对接内网 SSO"]},
                    {"id": "mc6", "title": "周期与投入", "color": "indigo", "tags": ["4–6 周全量投产", "预算可控、性价比最优"]},
                    {"id": "mc7", "title": "核心优势", "color": "emerald", "tags": ["核心能力自主掌握", "多模型秒级切换无锁定"]},
                    {"id": "mc8", "title": "主要风险", "color": "teal", "tags": ["需明确内部运维接口人", "按季度同步上游版本"]},
                ],
            },
            {
                "id": "mx-3",
                "title": "方案 C：全托管商业套件",
                "subtitle": "省人力 · 长期成本与绑定高",
                "color": "indigo",
                "recommended": False,
                "column": "right",
                "cards": [
                    {"id": "mc9", "title": "架构模式", "color": "indigo", "tags": ["厂商闭源一体机/套件", "黑盒封装交付"]},
                    {"id": "mc10", "title": "周期与投入", "color": "amber", "tags": ["商务采购周期长", "年度维保费用偏高"]},
                    {"id": "mc11", "title": "核心优势", "color": "sky", "tags": ["开箱即用功能全", "厂商兜底售后"]},
                    {"id": "mc12", "title": "主要风险", "color": "crimson", "tags": ["深度绑定单一生态", "定制化改造成本高"]},
                ],
            },
        ],
        "footer": {
            "enabled": True,
            "badge": "推荐建议",
            "text": "建议优先采用「方案 B（开源底座 + 政企安全增强）」，6 周内快速落地且长期掌握架构主动权。",
        },
    },
]


def get_template_by_id(template_id: str) -> Dict[str, Any]:
    for tmpl in TEMPLATES:
        if tmpl["id"] == template_id:
            return copy.deepcopy(tmpl)
    return copy.deepcopy(TEMPLATES[0])


def get_theme(theme_id: str) -> Dict[str, Any]:
    return THEMES.get(theme_id, THEMES["enterprise_blue"])


def get_accent(color_key: str, dark: bool = False) -> Dict[str, str]:
    pal = ACCENT_PALETTE.get(color_key, ACCENT_PALETTE["blue"])
    return {
        "main": pal["main"],
        "soft": pal["dark_soft"] if dark else pal["soft"],
        "border": pal["dark_border"] if dark else pal["border"],
    }


def normalize_diagram(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and fill defaults so malformed payloads never crash SVG/PPTX generation."""
    base = get_template_by_id(str(raw.get("id") or "ai_gateway_layered")) if not raw else copy.deepcopy(raw)
    layout = str(base.get("layout") or "layered")
    if layout not in ("layered", "dual_column", "swimlane", "matrix"):
        layout = "layered"
    theme_id = str(base.get("theme") or "enterprise_blue")
    if theme_id not in THEMES:
        theme_id = "enterprise_blue"

    layers = base.get("layers")
    if not isinstance(layers, list) or not layers:
        layers = copy.deepcopy(TEMPLATES[0]["layers"])

    clean_layers: List[Dict[str, Any]] = []
    for idx, lyr in enumerate(layers[:8]):
        cards_raw = lyr.get("cards") if isinstance(lyr, dict) else []
        if not isinstance(cards_raw, list):
            cards_raw = []
        clean_cards: List[Dict[str, Any]] = []
        for c_idx, c in enumerate(cards_raw[:8]):
            if not isinstance(c, dict):
                continue
            tags = c.get("tags") or []
            if isinstance(tags, str):
                tags = [t.strip() for t in re.split(r"[\n,，、;；]+", tags) if t.strip()]
            clean_cards.append(
                {
                    "id": str(c.get("id") or f"card-{idx}-{c_idx}"),
                    "title": str(c.get("title") or "模块"),
                    "color": str(c.get("color") or lyr.get("color") or "blue"),
                    "tags": [str(t).strip() for t in tags if str(t).strip()][:5],
                }
            )
        clean_layers.append(
            {
                "id": str(lyr.get("id") or f"layer-{idx + 1}"),
                "title": str(lyr.get("title") or f"层级 {idx + 1}"),
                "subtitle": str(lyr.get("subtitle") or ""),
                "color": str(lyr.get("color") or "blue"),
                "column": "right" if str(lyr.get("column") or "left") == "right" else "left",
                "recommended": bool(lyr.get("recommended", False)),
                "cards": clean_cards,
            }
        )

    def _clean_sidebar(sb: Any, fallback_title: str, fallback_color: str) -> Dict[str, Any]:
        if not isinstance(sb, dict):
            return {"enabled": False, "title": fallback_title, "color": fallback_color, "items": []}
        items = sb.get("items") or []
        if isinstance(items, str):
            items = [x.strip() for x in items.splitlines() if x.strip()]
        return {
            "enabled": bool(sb.get("enabled", False)),
            "title": str(sb.get("title") or fallback_title),
            "color": str(sb.get("color") or fallback_color),
            "items": [str(x).strip() for x in items if str(x).strip()][:8],
        }

    footer_raw = base.get("footer") if isinstance(base.get("footer"), dict) else {}
    return {
        "id": str(base.get("id") or "custom"),
        "name": str(base.get("name") or base.get("title") or "政企架构图"),
        "badge": str(base.get("badge") or "架构视图"),
        "layout": layout,
        "theme": theme_id,
        "title": str(base.get("title") or "企业级架构图"),
        "subtitle": str(base.get("subtitle") or ""),
        "showConnectors": bool(base.get("showConnectors", True)),
        "leftSidebar": _clean_sidebar(base.get("leftSidebar"), "安全合规护航", "crimson"),
        "rightSidebar": _clean_sidebar(base.get("rightSidebar"), "运维监控治理", "teal"),
        "layers": clean_layers,
        "footer": {
            "enabled": bool(footer_raw.get("enabled", True)),
            "badge": str(footer_raw.get("badge") or "核心结论"),
            "text": str(footer_raw.get("text") or ""),
        },
    }


# ---------------------------------------------------------------------------
# Shared Layout Geometry Engine (used by both SVG & native python-pptx!)
# ---------------------------------------------------------------------------


def compute_layout(raw_diagram: Dict[str, Any]) -> Dict[str, Any]:
    """Compute exact flat 1600x900 rectangles, text blocks, and connectors."""
    d = normalize_diagram(raw_diagram)
    theme = get_theme(d["theme"])
    is_dark = bool(theme["dark"])
    layout = d["layout"]

    margin_x = 36.0
    header_y = 22.0
    header_h = 84.0
    footer_enabled = d["footer"]["enabled"] and bool(d["footer"]["text"].strip())
    footer_h = 56.0
    footer_y = CANVAS_H - 22.0 - footer_h

    main_y = header_y + header_h + 18.0
    main_bottom = (footer_y - 16.0) if footer_enabled else (CANVAS_H - 24.0)
    main_h = max(200.0, main_bottom - main_y)

    # Sidebars (enabled on layered / dual_column if toggled on)
    left_sb_on = bool(d["leftSidebar"]["enabled"])
    right_sb_on = bool(d["rightSidebar"]["enabled"])
    sb_w = 186.0
    sb_gap = 16.0

    center_x = margin_x + (sb_w + sb_gap if left_sb_on else 0.0)
    center_right = CANVAS_W - margin_x - (sb_w + sb_gap if right_sb_on else 0.0)
    center_w = max(400.0, center_right - center_x)

    sidebars_geom: List[Dict[str, Any]] = []
    if left_sb_on:
        sidebars_geom.append(
            _build_sidebar_geom("left", margin_x, main_y, sb_w, main_h, d["leftSidebar"], theme, is_dark)
        )
    if right_sb_on:
        sidebars_geom.append(
            _build_sidebar_geom(
                "right",
                CANVAS_W - margin_x - sb_w,
                main_y,
                sb_w,
                main_h,
                d["rightSidebar"],
                theme,
                is_dark,
            )
        )

    layers = d["layers"]
    layers_geom: List[Dict[str, Any]] = []
    connectors_geom: List[Dict[str, Any]] = []

    if layout == "layered":
        n = len(layers)
        gap_y = 22.0 if d["showConnectors"] else 14.0
        lyr_h = (main_h - gap_y * max(0, n - 1)) / max(1, n)
        label_w = 188.0

        for idx, lyr in enumerate(layers):
            ly = main_y + idx * (lyr_h + gap_y)
            acc = get_accent(lyr["color"], is_dark)
            cards_area_x = center_x + label_w + 14.0
            cards_area_w = center_w - label_w - 26.0
            cards_geom = _layout_cards_horizontal(
                lyr["cards"], cards_area_x, ly + 12.0, cards_area_w, lyr_h - 24.0, theme, is_dark
            )
            layers_geom.append(
                {
                    "id": lyr["id"],
                    "index": idx,
                    "mode": "layered",
                    "x": center_x,
                    "y": ly,
                    "w": center_w,
                    "h": lyr_h,
                    "label_box": {"x": center_x + 10.0, "y": ly + 10.0, "w": label_w - 10.0, "h": lyr_h - 20.0},
                    "title": lyr["title"],
                    "subtitle": lyr["subtitle"],
                    "accent": acc,
                    "recommended": False,
                    "cards": cards_geom,
                }
            )
            if d["showConnectors"] and idx < n - 1:
                cx = center_x + label_w + (center_w - label_w) / 2.0
                connectors_geom.append(
                    {"dir": "down", "cx": cx, "cy": ly + lyr_h + gap_y / 2.0, "color": theme["connector"]}
                )

    elif layout == "dual_column":
        left_layers = [l for l in layers if l.get("column") != "right"]
        right_layers = [l for l in layers if l.get("column") == "right"]
        if not left_layers or not right_layers:
            mid = max(1, (len(layers) + 1) // 2)
            left_layers = layers[:mid]
            right_layers = layers[mid:] if len(layers) > mid else []

        col_gap = 34.0 if d["showConnectors"] else 20.0
        col_w = (center_w - col_gap) / 2.0 if right_layers else center_w
        columns = [(center_x, left_layers)]
        if right_layers:
            columns.append((center_x + col_w + col_gap, right_layers))

        global_idx = 0
        for col_x, col_items in columns:
            n = len(col_items)
            gap_y = 16.0
            lyr_h = (main_h - gap_y * max(0, n - 1)) / max(1, n)
            hdr_h = 46.0
            for idx, lyr in enumerate(col_items):
                ly = main_y + idx * (lyr_h + gap_y)
                acc = get_accent(lyr["color"], is_dark)
                cards_geom = _layout_cards_horizontal(
                    lyr["cards"], col_x + 14.0, ly + hdr_h + 12.0, col_w - 28.0, lyr_h - hdr_h - 24.0, theme, is_dark
                )
                layers_geom.append(
                    {
                        "id": lyr["id"],
                        "index": global_idx,
                        "mode": "dual_column",
                        "x": col_x,
                        "y": ly,
                        "w": col_w,
                        "h": lyr_h,
                        "header_box": {"x": col_x, "y": ly, "w": col_w, "h": hdr_h},
                        "title": lyr["title"],
                        "subtitle": lyr["subtitle"],
                        "accent": acc,
                        "recommended": bool(lyr.get("recommended", False)),
                        "cards": cards_geom,
                    }
                )
                global_idx += 1

        if d["showConnectors"] and len(columns) == 2:
            mid_x = center_x + col_w + col_gap / 2.0
            for frac in (0.33, 0.67):
                connectors_geom.append(
                    {"dir": "bi", "cx": mid_x, "cy": main_y + main_h * frac, "color": theme["connector"]}
                )

    elif layout in ("swimlane", "matrix"):
        n = len(layers)
        gap_x = 32.0 if (layout == "swimlane" and d["showConnectors"]) else 18.0
        col_w = (center_w - gap_x * max(0, n - 1)) / max(1, n)
        hdr_h = 68.0

        for idx, lyr in enumerate(layers):
            lx = center_x + idx * (col_w + gap_x)
            acc = get_accent(lyr["color"], is_dark)
            cards_geom = _layout_cards_vertical(
                lyr["cards"], lx + 14.0, main_y + hdr_h + 14.0, col_w - 28.0, main_h - hdr_h - 28.0, theme, is_dark
            )
            layers_geom.append(
                {
                    "id": lyr["id"],
                    "index": idx,
                    "mode": layout,
                    "x": lx,
                    "y": main_y,
                    "w": col_w,
                    "h": main_h,
                    "header_box": {"x": lx, "y": main_y, "w": col_w, "h": hdr_h},
                    "title": lyr["title"],
                    "subtitle": lyr["subtitle"],
                    "accent": acc,
                    "recommended": bool(lyr.get("recommended", False)),
                    "cards": cards_geom,
                }
            )
            if layout == "swimlane" and d["showConnectors"] and idx < n - 1:
                connectors_geom.append(
                    {
                        "dir": "right",
                        "cx": lx + col_w + gap_x / 2.0,
                        "cy": main_y + hdr_h / 2.0,
                        "color": theme["connector"],
                    }
                )

    return {
        "diagram": d,
        "theme": theme,
        "canvas": {"w": CANVAS_W, "h": CANVAS_H},
        "header": {
            "x": margin_x,
            "y": header_y,
            "w": CANVAS_W - 2 * margin_x,
            "h": header_h,
            "title": d["title"],
            "subtitle": d["subtitle"],
            "badge": d["badge"],
        },
        "sidebars": sidebars_geom,
        "layers": layers_geom,
        "connectors": connectors_geom,
        "footer": {
            "enabled": footer_enabled,
            "x": margin_x,
            "y": footer_y,
            "w": CANVAS_W - 2 * margin_x,
            "h": footer_h,
            "badge": d["footer"]["badge"],
            "text": d["footer"]["text"],
        },
    }


def _build_sidebar_geom(
    side: str,
    x: float,
    y: float,
    w: float,
    h: float,
    sb: Dict[str, Any],
    theme: Dict[str, Any],
    is_dark: bool,
) -> Dict[str, Any]:
    acc = get_accent(sb["color"], is_dark)
    hdr_h = 54.0
    items = sb.get("items") or []
    items_geom: List[Dict[str, Any]] = []
    if items:
        pad = 12.0
        gap = 10.0
        avail_h = max(80.0, h - hdr_h - pad * 2)
        item_h = min(110.0, (avail_h - gap * max(0, len(items) - 1)) / len(items))
        for idx, text in enumerate(items):
            items_geom.append(
                {
                    "x": x + pad,
                    "y": y + hdr_h + pad + idx * (item_h + gap),
                    "w": w - pad * 2,
                    "h": item_h,
                    "text": text,
                }
            )
    return {
        "side": side,
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "header_h": hdr_h,
        "title": sb["title"],
        "accent": acc,
        "items": items_geom,
    }


def _layout_cards_horizontal(
    cards: List[Dict[str, Any]],
    x: float,
    y: float,
    w: float,
    h: float,
    theme: Dict[str, Any],
    is_dark: bool,
) -> List[Dict[str, Any]]:
    if not cards:
        return []
    n = len(cards)
    gap = 12.0
    cw = (w - gap * max(0, n - 1)) / n
    out = []
    for idx, c in enumerate(cards):
        acc = get_accent(c.get("color", "blue"), is_dark)
        out.append(
            {
                "id": c["id"],
                "x": x + idx * (cw + gap),
                "y": y,
                "w": cw,
                "h": max(48.0, h),
                "title": c["title"],
                "tags": c.get("tags", []),
                "accent": acc,
            }
        )
    return out


def _layout_cards_vertical(
    cards: List[Dict[str, Any]],
    x: float,
    y: float,
    w: float,
    h: float,
    theme: Dict[str, Any],
    is_dark: bool,
) -> List[Dict[str, Any]]:
    if not cards:
        return []
    n = len(cards)
    gap = 12.0
    ch = (h - gap * max(0, n - 1)) / n
    out = []
    for idx, c in enumerate(cards):
        acc = get_accent(c.get("color", "blue"), is_dark)
        out.append(
            {
                "id": c["id"],
                "x": x,
                "y": y + idx * (ch + gap),
                "w": max(80.0, w),
                "h": max(44.0, ch),
                "title": c["title"],
                "tags": c.get("tags", []),
                "accent": acc,
            }
        )
    return out


# ---------------------------------------------------------------------------
# Pure Vector SVG Renderer (System Fonts ONLY, Zero External URLs)
# ---------------------------------------------------------------------------


def _esc(text: str) -> str:
    return html_lib.escape(str(text or ""), quote=True)


def _wrap_text(text: str, max_width_px: float, font_size: float, max_lines: int = 3) -> List[str]:
    """Wrap CJK/ASCII text cleanly so SVG text never overflows its box."""
    s = str(text or "").strip()
    if not s:
        return []
    cap = max(4.0, max_width_px / max(font_size, 8.0))
    lines: List[str] = []
    cur = ""
    units = 0.0
    for ch in s:
        u = 1.02 if ord(ch) > 127 else (0.38 if ch in " .,;:!|il1" else 0.58)
        if units + u > cap and cur:
            lines.append(cur)
            if len(lines) >= max_lines:
                lines[-1] = lines[-1][:-1] + "…" if len(lines[-1]) > 1 else lines[-1]
                return lines
            cur = ch
            units = u
        else:
            cur += ch
            units += u
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def render_svg(raw_diagram: Dict[str, Any], include_xmlns: bool = True) -> str:
    """Render a crisp 1600x900 pure-vector SVG using system fonts ONLY."""
    g = compute_layout(raw_diagram)
    t = g["theme"]
    ns = ' xmlns="http://www.w3.org/2000/svg"' if include_xmlns else ""
    parts: List[str] = [
        f'<svg{ns} viewBox="0 0 {int(CANVAS_W)} {int(CANVAS_H)}" width="{int(CANVAS_W)}" height="{int(CANVAS_H)}" font-family=\'{SYSTEM_FONT_STACK}\'>',
        f'  <rect x="0" y="0" width="{int(CANVAS_W)}" height="{int(CANVAS_H)}" fill="{t["bg"]}"/>',
    ]

    # Header
    h = g["header"]
    parts.append(f'  <g data-section="header">')
    parts.append(f'    <rect x="{h["x"]:.1f}" y="{h["y"]:.1f}" width="{h["w"]:.1f}" height="{h["h"]:.1f}" rx="12" fill="{t["header_bg"]}"/>')
    parts.append(f'    <rect x="{h["x"]:.1f}" y="{h["y"]:.1f}" width="8" height="{h["h"]:.1f}" rx="4" fill="{t["header_accent"]}"/>')
    parts.append(
        f'    <text x="{h["x"] + 28:.1f}" y="{h["y"] + 38:.1f}" font-size="27" font-weight="700" fill="{t["header_title"]}">{_esc(h["title"])}</text>'
    )
    if h["subtitle"]:
        parts.append(
            f'    <text x="{h["x"] + 28:.1f}" y="{h["y"] + 66:.1f}" font-size="14.5" fill="{t["header_sub"]}">{_esc(h["subtitle"])}</text>'
        )
    if h["badge"]:
        pill_w = min(220.0, max(120.0, len(h["badge"]) * 15.0 + 36.0))
        pill_x = h["x"] + h["w"] - pill_w - 20.0
        pill_y = h["y"] + (h["h"] - 34.0) / 2.0
        parts.append(
            f'    <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="34" rx="17" fill="{t["header_pill_bg"]}"/>'
        )
        parts.append(
            f'    <text x="{pill_x + pill_w / 2:.1f}" y="{pill_y + 22:.1f}" text-anchor="middle" font-size="13.5" font-weight="600" fill="{t["header_pill_text"]}">{_esc(h["badge"])}</text>'
        )
    parts.append("  </g>")

    # Sidebars
    for sb in g["sidebars"]:
        acc = sb["accent"]
        parts.append(f'  <g data-section="sidebar-{sb["side"]}">')
        parts.append(
            f'    <rect x="{sb["x"]:.1f}" y="{sb["y"]:.1f}" width="{sb["w"]:.1f}" height="{sb["h"]:.1f}" rx="12" fill="{acc["soft"]}" stroke="{acc["border"]}" stroke-width="1.5"/>'
        )
        parts.append(
            f'    <rect x="{sb["x"]:.1f}" y="{sb["y"]:.1f}" width="{sb["w"]:.1f}" height="{sb["header_h"]:.1f}" rx="12" fill="{acc["main"]}"/>'
        )
        sb_lines = _wrap_text(sb["title"], sb["w"] - 18, 14.5, max_lines=2)
        base_ty = sb["y"] + (32.0 if len(sb_lines) == 1 else 23.0)
        for li, line in enumerate(sb_lines):
            parts.append(
                f'    <text x="{sb["x"] + sb["w"] / 2:.1f}" y="{base_ty + li * 19:.1f}" text-anchor="middle" font-size="14.5" font-weight="700" fill="#FFFFFF">{_esc(line)}</text>'
            )
        for it in sb["items"]:
            parts.append(
                f'    <rect x="{it["x"]:.1f}" y="{it["y"]:.1f}" width="{it["w"]:.1f}" height="{it["h"]:.1f}" rx="8" fill="{t["layer_bg"]}" stroke="{acc["border"]}" stroke-width="1"/>'
            )
            ilines = _wrap_text(it["text"], it["w"] - 20, 13.0, max_lines=3)
            start_y = it["y"] + (it["h"] - len(ilines) * 18.0) / 2.0 + 13.5
            for li, line in enumerate(ilines):
                parts.append(
                    f'    <text x="{it["x"] + it["w"] / 2:.1f}" y="{start_y + li * 18:.1f}" text-anchor="middle" font-size="13" font-weight="500" fill="{t["text_primary"]}">{_esc(line)}</text>'
                )
        parts.append("  </g>")

    # Layers / Columns / Swimlanes / Matrix
    for lyr in g["layers"]:
        acc = lyr["accent"]
        mode = lyr["mode"]
        rec = lyr.get("recommended", False)
        stroke_col = acc["main"] if rec else t["layer_border"]
        stroke_w = "2.5" if rec else "1.5"
        parts.append(f'  <g data-layer-id="{_esc(lyr["id"])}">')
        parts.append(
            f'    <rect x="{lyr["x"]:.1f}" y="{lyr["y"]:.1f}" width="{lyr["w"]:.1f}" height="{lyr["h"]:.1f}" rx="12" fill="{t["layer_bg"]}" stroke="{stroke_col}" stroke-width="{stroke_w}"/>'
        )

        if mode == "layered":
            lb = lyr["label_box"]
            parts.append(
                f'    <rect x="{lb["x"]:.1f}" y="{lb["y"]:.1f}" width="{lb["w"]:.1f}" height="{lb["h"]:.1f}" rx="9" fill="{acc["main"]}"/>'
            )
            tlines = _wrap_text(lyr["title"], lb["w"] - 18, 16.0, max_lines=2)
            has_sub = bool(lyr["subtitle"])
            block_h = len(tlines) * 21.0 + (18.0 if has_sub else 0.0)
            ty = lb["y"] + (lb["h"] - block_h) / 2.0 + 16.0
            for li, line in enumerate(tlines):
                parts.append(
                    f'    <text x="{lb["x"] + lb["w"] / 2:.1f}" y="{ty + li * 21:.1f}" text-anchor="middle" font-size="16" font-weight="700" fill="#FFFFFF">{_esc(line)}</text>'
                )
            if has_sub:
                sub_line = _wrap_text(lyr["subtitle"], lb["w"] - 16, 11.5, max_lines=1)[0]
                parts.append(
                    f'    <text x="{lb["x"] + lb["w"] / 2:.1f}" y="{ty + len(tlines) * 21 + 2:.1f}" text-anchor="middle" font-size="11.5" fill="#E2E8F0">{_esc(sub_line)}</text>'
                )
        else:
            hb = lyr["header_box"]
            parts.append(
                f'    <rect x="{hb["x"]:.1f}" y="{hb["y"]:.1f}" width="{hb["w"]:.1f}" height="{hb["h"]:.1f}" rx="12" fill="{acc["main"]}"/>'
            )
            if mode == "dual_column":
                parts.append(
                    f'    <text x="{hb["x"] + 16:.1f}" y="{hb["y"] + 29:.1f}" font-size="16" font-weight="700" fill="#FFFFFF">{_esc(lyr["title"])}</text>'
                )
                if lyr["subtitle"]:
                    parts.append(
                        f'    <text x="{hb["x"] + hb["w"] - 16:.1f}" y="{hb["y"] + 28:.1f}" text-anchor="end" font-size="12" fill="#E2E8F0">{_esc(lyr["subtitle"])}</text>'
                    )
            else:
                parts.append(
                    f'    <text x="{hb["x"] + hb["w"] / 2:.1f}" y="{hb["y"] + 29:.1f}" text-anchor="middle" font-size="16.5" font-weight="700" fill="#FFFFFF">{_esc(lyr["title"])}</text>'
                )
                if lyr["subtitle"]:
                    parts.append(
                        f'    <text x="{hb["x"] + hb["w"] / 2:.1f}" y="{hb["y"] + 52:.1f}" text-anchor="middle" font-size="12.5" fill="#E2E8F0">{_esc(lyr["subtitle"])}</text>'
                    )
                if rec:
                    parts.append(
                        f'    <rect x="{hb["x"] + hb["w"] - 76:.1f}" y="{hb["y"] + 8:.1f}" width="66" height="22" rx="11" fill="#FDE047"/>'
                    )
                    parts.append(
                        f'    <text x="{hb["x"] + hb["w"] - 43:.1f}" y="{hb["y"] + 23:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="#0F172A">推荐</text>'
                    )

        # Render cards inside layer
        for c in lyr["cards"]:
            cacc = c["accent"]
            parts.append(f'    <g data-card-id="{_esc(c["id"])}">')
            parts.append(
                f'      <rect x="{c["x"]:.1f}" y="{c["y"]:.1f}" width="{c["w"]:.1f}" height="{c["h"]:.1f}" rx="9" fill="{cacc["soft"]}" stroke="{cacc["border"]}" stroke-width="1.2"/>'
            )
            parts.append(
                f'      <rect x="{c["x"]:.1f}" y="{c["y"]:.1f}" width="5" height="{c["h"]:.1f}" rx="2.5" fill="{cacc["main"]}"/>'
            )
            title_lines = _wrap_text(c["title"], c["w"] - 26, 14.5, max_lines=1)
            ctitle = title_lines[0] if title_lines else ""
            title_y = c["y"] + (24.0 if c["h"] >= 96 else 21.0)
            parts.append(
                f'      <text x="{c["x"] + 16:.1f}" y="{title_y:.1f}" font-size="14.5" font-weight="700" fill="{t["text_primary"]}">{_esc(ctitle)}</text>'
            )
            tags = c.get("tags") or []
            if tags:
                avail_tag_h = c["h"] - (title_y - c["y"]) - 10.0
                max_tags = max(1, min(len(tags), int(avail_tag_h // 19.0)))
                line_gap = min(21.0, max(17.5, avail_tag_h / max(1, max_tags)))
                for ti, tag in enumerate(tags[:max_tags]):
                    tag_txt = _wrap_text(f"• {tag}", c["w"] - 26, 12.5, max_lines=1)[0]
                    parts.append(
                        f'      <text x="{c["x"] + 16:.1f}" y="{title_y + 21.0 + ti * line_gap:.1f}" font-size="12.5" fill="{t["text_secondary"]}">{_esc(tag_txt)}</text>'
                    )
            parts.append("    </g>")

        parts.append("  </g>")

    # Crisp geometric flow connectors (no spaghetti curves!)
    for conn in g["connectors"]:
        cx, cy, col = conn["cx"], conn["cy"], conn["color"]
        if conn["dir"] == "down":
            parts.append(
                f'  <polygon points="{cx - 9:.1f},{cy - 5:.1f} {cx + 9:.1f},{cy - 5:.1f} {cx:.1f},{cy + 6:.1f}" fill="{col}"/>'
            )
        elif conn["dir"] == "right":
            parts.append(
                f'  <polygon points="{cx - 6:.1f},{cy - 10:.1f} {cx + 8:.1f},{cy:.1f} {cx - 6:.1f},{cy + 10:.1f}" fill="{col}"/>'
            )
        elif conn["dir"] == "bi":
            parts.append(
                f'  <polygon points="{cx - 10:.1f},{cy:.1f} {cx - 2:.1f},{cy - 7:.1f} {cx - 2:.1f},{cy + 7:.1f}" fill="{col}"/>'
            )
            parts.append(
                f'  <polygon points="{cx + 10:.1f},{cy:.1f} {cx + 2:.1f},{cy - 7:.1f} {cx + 2:.1f},{cy + 7:.1f}" fill="{col}"/>'
            )

    # Bottom conclusion bar
    f = g["footer"]
    if f["enabled"]:
        parts.append('  <g data-section="footer">')
        parts.append(
            f'    <rect x="{f["x"]:.1f}" y="{f["y"]:.1f}" width="{f["w"]:.1f}" height="{f["h"]:.1f}" rx="10" fill="{t["footer_bg"]}" stroke="{t["layer_border"]}" stroke-width="1"/>'
        )
        badge_w = 118.0
        parts.append(
            f'    <rect x="{f["x"] + 12:.1f}" y="{f["y"] + 11:.1f}" width="{badge_w:.1f}" height="{f["h"] - 22:.1f}" rx="7" fill="{t["footer_badge_bg"]}"/>'
        )
        parts.append(
            f'    <text x="{f["x"] + 12 + badge_w / 2:.1f}" y="{f["y"] + f["h"] / 2 + 5:.1f}" text-anchor="middle" font-size="14" font-weight="700" fill="{t["footer_badge_text"]}">{_esc(f["badge"])}</text>'
        )
        ftxt = _wrap_text(f["text"], f["w"] - badge_w - 48.0, 15.0, max_lines=1)
        parts.append(
            f'    <text x="{f["x"] + badge_w + 28:.1f}" y="{f["y"] + f["h"] / 2 + 5.5:.1f}" font-size="15" font-weight="600" fill="{t["footer_text"]}">{_esc(ftxt[0] if ftxt else "")}</text>'
        )
        parts.append("  </g>")

    parts.append("</svg>")
    return "\n".join(parts)
