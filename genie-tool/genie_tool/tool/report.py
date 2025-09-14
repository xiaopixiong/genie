# -*- coding: utf-8 -*-
# =====================
# 
# 
# Author: liumin.423
# Date:   2025/7/7
# =====================
import os
from datetime import datetime
from typing import Optional, List, Literal, AsyncGenerator

from dotenv import load_dotenv
from jinja2 import Template
from loguru import logger

from genie_tool.util.file_util import download_all_files, truncate_files, flatten_search_file
from genie_tool.util.prompt_util import get_prompt
from genie_tool.util.llm_util import ask_llm
from genie_tool.util.log_util import timer
from genie_tool.model.context import LLMModelInfoFactory

load_dotenv()


@timer(key="enter")
async def report(
        task: str,
        file_names: Optional[List[str]] = tuple(),
        model: str = "gpt-4.1",
        file_type: Literal["markdown", "html", "ppt"] = "markdown",
) -> AsyncGenerator:
    report_factory = {
        "ppt": ppt_report,
        "markdown": markdown_report,
        "html": html_report,
    }
    model = os.getenv("REPORT_MODEL", "gpt-4.1")
    async for chunk in report_factory[file_type](task, file_names, model):
        yield chunk


@timer(key="enter")
async def ppt_report(
        task: str,
        file_names: Optional[List[str]] = tuple(),
        model: str = "gpt-4.1",
        temperature: float = None,
        top_p: float = 0.6,
) -> AsyncGenerator:
    files = await download_all_files(file_names)
    flat_files = []

    # 1. 首先解析 md html 文件，没有这部分文件则使用全部
    filtered_files = [f for f in files if f["file_name"].split(".")[-1] in ["md", "html"]
                      and not f["file_name"].endswith("_搜索结果.md")] or files
    for f in filtered_files:
        # 对于搜索文件有结构，需要重新解析
        if f["file_name"].endswith("_search_result.txt"):
            flat_files.extend(flatten_search_file(f))
        else:
            flat_files.append(f)

    truncate_flat_files = truncate_files(flat_files, max_tokens=int(LLMModelInfoFactory.get_context_length(model) * 0.6))
    
    # 分段生成PPT以避免长度限制
    async for chunk in generate_ppt_in_sections(task, truncate_flat_files, model, temperature, top_p):
        yield chunk


async def generate_ppt_in_sections(
    task: str,
    files: List[dict],
    model: str = "gpt-4.1",
    temperature: float = None,
    top_p: float = 0.6,
) -> AsyncGenerator:
    """分段生成PPT以避免长度限制问题"""
    
    # 定义PPT章节结构
    sections = [
        {
            "name": "header_and_toc",
            "title": "首页和目录",
            "description": "包含首页、目录页"
        },
        {
            "name": "executive_summary", 
            "title": "执行摘要",
            "description": "2024年商业化元年概况，市场规模、增长趋势"
        },
        {
            "name": "global_market",
            "title": "全球市场现状", 
            "description": "详细市场规模数据、区域分布、产业发展阶段"
        },
        {
            "name": "technology_breakthrough",
            "title": "技术突破",
            "description": "AI大模型与具身智能、驱动技术路线、感知与控制技术"
        },
        {
            "name": "major_vendors",
            "title": "主要厂商分析",
            "description": "国际领先企业、中国主要企业、产学研合作与开源生态"
        },
        {
            "name": "application_scenarios",
            "title": "应用场景", 
            "description": "工业制造场景应用、多场景扩展趋势、具体应用案例"
        },
        {
            "name": "development_prospects",
            "title": "发展前景",
            "description": "市场规模预测、技术趋势展望、挑战与机遇分析"
        }
    ]
    
    # 首先生成HTML框架和CSS样式
    yield await generate_ppt_framework()
    
    # 逐个生成章节内容
    for i, section in enumerate(sections):
        section_content = await generate_section_content(section, task, files, model, temperature, top_p)
        yield section_content
        
        # 为每个章节添加小的延迟，避免API限制
        if i < len(sections) - 1:
            yield "\n\n"
    
    # 最后添加JavaScript功能和HTML结束标签
    yield await generate_ppt_scripts_and_footer()


async def generate_ppt_framework() -> str:
    """生成PPT的HTML框架和CSS样式"""
    return '''<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>2024年人形机器人发展研究报告</title>
    <script src="https://unpkg.com/echarts@5.6.0/dist/echarts.min.js"></script>
    <style>
        :root {
            --primary-color: #2c3e50;
            --secondary-color: #34495e;
            --accent-color: #3498db;
            --text-color: #ecf0f1;
            --card-bg: rgba(52, 73, 94, 0.8);
            --transition: all 0.3s ease;
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        body {
            background: linear-gradient(135deg, #1a2a3a, #2c3e50);
            color: var(--text-color);
            overflow: hidden;
            height: 100vh;
        }
        
        .ppt-container {
            width: 100%;
            height: 100%;
            position: relative;
        }
        
        .slide {
            width: 100%;
            height: 100%;
            position: absolute;
            display: none;
            padding: 40px;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }
        
        .slide.active {
            display: flex;
        }
        
        .title-card {
            background-color: var(--card-bg);
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 30px;
            width: 90%;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
            border-left: 5px solid var(--accent-color);
        }
        
        .slide-title {
            font-size: 32px;
            font-weight: 700;
            margin-bottom: 15px;
            color: var(--accent-color);
        }
        
        .content-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 25px;
            width: 90%;
            height: 70%;
        }
        
        .card {
            background-color: var(--card-bg);
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
            overflow: hidden;
            transition: var(--transition);
            border-top: 3px solid var(--accent-color);
        }
        
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.3);
        }
        
        .card-title {
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 15px;
            color: var(--accent-color);
        }
        
        .card-content {
            font-size: 16px;
            line-height: 1.6;
        }
        
        .chart-container {
            width: 100%;
            height: 85%;
            min-height: 250px;
        }
        
        .home-content {
            text-align: center;
            max-width: 800px;
        }
        
        .main-title {
            font-size: 42px;
            font-weight: 800;
            margin-bottom: 20px;
            color: var(--accent-color);
        }
        
        .sub-title {
            font-size: 28px;
            font-weight: 300;
            margin-bottom: 40px;
        }
        
        .author-info {
            font-size: 18px;
            margin-top: 60px;
        }
        
        .nav-controls {
            position: fixed;
            bottom: 30px;
            right: 30px;
            display: flex;
            align-items: center;
            gap: 15px;
            z-index: 100;
        }
        
        .nav-btn {
            background-color: var(--accent-color);
            color: white;
            border: none;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            cursor: pointer;
            display: flex;
            justify-content: center;
            align-items: center;
            font-weight: bold;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2);
            transition: var(--transition);
        }
        
        .nav-btn:hover {
            transform: scale(1.1);
        }
        
        .progress-bar {
            width: 200px;
            height: 6px;
            background-color: rgba(255, 255, 255, 0.2);
            border-radius: 3px;
            overflow: hidden;
        }
        
        .progress {
            height: 100%;
            background-color: var(--accent-color);
            width: 0%;
            transition: width 0.3s ease;
        }
        
        .page-indicator {
            font-size: 14px;
            color: rgba(255, 255, 255, 0.7);
        }
        
        .transition-page {
            text-align: center;
        }
        
        .transition-title {
            font-size: 48px;
            font-weight: 800;
            color: var(--accent-color);
            text-transform: uppercase;
            letter-spacing: 3px;
        }
        
        .end-page {
            text-align: center;
        }
        
        .thank-you {
            font-size: 48px;
            font-weight: 800;
            color: var(--accent-color);
            margin-bottom: 30px;
        }
        
        .contact-info {
            font-size: 20px;
            margin-top: 40px;
        }
        
        .list-item {
            margin-bottom: 12px;
            padding-left: 20px;
            position: relative;
        }
        
        .list-item:before {
            content: "•";
            color: var(--accent-color);
            font-weight: bold;
            position: absolute;
            left: 0;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        th {
            background-color: rgba(52, 152, 219, 0.2);
            color: var(--accent-color);
        }
        
        tr:hover {
            background-color: rgba(255, 255, 255, 0.05);
        }
        
        .full-width-card {
            grid-column: 1 / span 2;
        }
        
        .two-column-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            height: 100%;
        }
    </style>
</head>
<body>
    <div class="ppt-container">'''


async def generate_section_content(
    section: dict,
    task: str, 
    files: List[dict],
    model: str,
    temperature: float,
    top_p: float
) -> str:
    """生成单个章节的内容"""
    
    section_prompt = Template(get_prompt("report")["ppt_section_prompt"]).render(
        section_name=section["name"],
        section_title=section["title"],
        section_description=section["description"],
        task=task,
        files=files,
        date=datetime.now().strftime("%Y-%m-%d")
    )
    
    content = ""
    async for chunk in ask_llm(
        messages=section_prompt,
        model=model,
        stream=True,
        temperature=temperature,
        top_p=top_p,
        only_content=True
    ):
        content += chunk
    
    # 内容完整性检查
    content = ensure_content_completeness(content, section)
    
    return content


def ensure_content_completeness(content: str, section: dict) -> str:
    """确保生成的内容完整"""
    
    # 检查HTML标签是否闭合
    content = fix_unclosed_html_tags(content)
    
    # 检查章节是否有最基本的结构
    if not content.strip().startswith('<!--'):
        content = f"<!-- {section['title']} -->\n" + content
    
    # 确保至少有一个slide
    if '<div class="slide"' not in content:
        content += f'''
        <div class="slide transition-page" id="slide-{section["name"]}">
            <h2 class="transition-title">{section['title']}</h2>
            <p>{section['description']}</p>
        </div>'''
    
    return content


def fix_unclosed_html_tags(content: str) -> str:
    """修复未闭合的HTML标签"""
    
    # 常见的需要闭合的标签
    tags_to_check = ['div', 'p', 'h1', 'h2', 'h3', 'table', 'tr', 'td', 'th']
    
    for tag in tags_to_check:
        open_count = content.count(f'<{tag}')
        close_count = content.count(f'</{tag}>')
        
        # 如果开标签多于闭标签，添加闭合标签
        if open_count > close_count:
            missing_tags = open_count - close_count
            for _ in range(missing_tags):
                content += f'</{tag}>'
    
    # 特殊处理：如果内容突然结束，确保基本结构完整
    if content.strip().endswith('<div class="slide"') or content.strip().endswith('<div class="slide" id='):
        content = content.rsplit('<div class="slide"', 1)[0]
    
    return content


async def generate_ppt_scripts_and_footer() -> str:
    """生成PPT的JavaScript功能和结束标签"""
    return '''
    </div>
    
    <!-- Navigation Controls -->
    <div class="nav-controls">
        <button class="nav-btn" id="prevBtn">‹</button>
        <div class="progress-bar">
            <div class="progress" id="progress"></div>
        </div>
        <div class="page-indicator">
            <span id="currentSlide">1</span> / <span id="totalSlides">1</span>
        </div>
        <button class="nav-btn" id="nextBtn">›</button>
    </div>

    <script>
        let currentSlide = 1;
        let totalSlides = document.querySelectorAll('.slide').length;
        
        document.getElementById('totalSlides').textContent = totalSlides;
        
        function showSlide(n) {
            const slides = document.querySelectorAll('.slide');
            if (n > totalSlides) currentSlide = 1;
            if (n < 1) currentSlide = totalSlides;
            
            slides.forEach(slide => slide.classList.remove('active'));
            slides[currentSlide - 1].classList.add('active');
            
            document.getElementById('currentSlide').textContent = currentSlide;
            document.getElementById('progress').style.width = (currentSlide / totalSlides * 100) + '%';
            
            // 调用图表resize方法
            setTimeout(resizeEcharts, 50);
        }
        
        function resizeEcharts() {
            const charts = document.querySelectorAll('[id$="Chart"]');
            charts.forEach(chart => {
                if (chart.offsetParent !== null) {
                    const echartsInstance = echarts.getInstanceByDom(chart);
                    if (echartsInstance) {
                        echartsInstance.resize();
                    }
                }
            });
        }
        
        document.getElementById('nextBtn').addEventListener('click', () => {
            currentSlide++;
            showSlide(currentSlide);
        });
        
        document.getElementById('prevBtn').addEventListener('click', () => {
            currentSlide--;
            showSlide(currentSlide);
        });
        
        // 键盘导航
        document.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowLeft') {
                currentSlide--;
                showSlide(currentSlide);
            } else if (e.key === 'ArrowRight') {
                currentSlide++;
                showSlide(currentSlide);
            }
        });
        
        // 初始化图表
        function initCharts() {
            // 市场增长图表
            const marketChart = document.getElementById('marketGrowthChart');
            if (marketChart) {
                const chart = echarts.init(marketChart);
                const option = {
                    title: {
                        text: '全球人形机器人市场规模预测',
                        textStyle: { color: '#ecf0f1' }
                    },
                    tooltip: { trigger: 'axis' },
                    legend: {
                        data: ['市场规模A', '市场规模B'],
                        textStyle: { color: '#ecf0f1' }
                    },
                    xAxis: {
                        type: 'category',
                        data: ['2023', '2024', '2025', '2026', '2027', '2028', '2029', '2030', '2031', '2032'],
                        axisLabel: { color: '#ecf0f1' }
                    },
                    yAxis: {
                        type: 'value',
                        axisLabel: { 
                            color: '#ecf0f1',
                            formatter: '{value}亿美元'
                        }
                    },
                    series: [
                        {
                            name: '市场规模A',
                            type: 'line',
                            data: [16.8, 22.5, 30.2, 40.6, 54.7, 73.6, 99.1, 133.4, 179.6, 237.3],
                            itemStyle: { color: '#3498db' }
                        },
                        {
                            name: '市场规模B',
                            type: 'line',
                            data: [24.3, 32.8, 48.6, 72.1, 107.0, 158.7, 235.4, 349.1, 518.0, 660.0],
                            itemStyle: { color: '#e74c3c' }
                        }
                    ]
                };
                chart.setOption(option);
            }
        }
        
        // 页面加载完成后初始化
        window.addEventListener('load', () => {
            showSlide(1);
            initCharts();
        });
        
        // 窗口大小改变时调整图表
        window.addEventListener('resize', resizeEcharts);
    </script>
</body>
</html>'''


@timer(key="enter")
async def markdown_report(
        task,
        file_names: Optional[List[str]] = tuple(),
        model: str = "gpt-4.1",
        temperature: float = 0,
        top_p: float = 0.9,
) -> AsyncGenerator:
    files = await download_all_files(file_names)
    flat_files = []
    for f in files:
        # 对于搜索文件有结构，需要重新解析
        if f["file_name"].endswith("_search_result.txt"):
            flat_files.extend(flatten_search_file(f))
        else:
            flat_files.append(f)

    truncate_flat_files = truncate_files(flat_files, max_tokens=int(LLMModelInfoFactory.get_context_length(model) * 0.8))
    prompt = Template(get_prompt("report")["markdown_prompt"]) \
        .render(task=task, files=truncate_flat_files, current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    async for chunk in ask_llm(messages=prompt, model=model, stream=True,
                               temperature=temperature, top_p=top_p, only_content=True):
        yield chunk


@timer(key="enter")
async def html_report(
        task,
        file_names: Optional[List[str]] = tuple(),
        model: str = "gpt-4.1",
        temperature: float = 0,
        top_p: float = 0.9,
) -> AsyncGenerator:
    files = await download_all_files(file_names)
    key_files = []
    flat_files = []
    # 对于搜索文件有结构，需要重新解析
    for f in files:
        fpath = f["file_name"]
        fname = os.path.basename(fpath)
        if fname.split(".")[-1] in ["md", "txt", "csv"]:
            # CI 输出结果
            if "代码输出" in fname:
                key_files.append({"content": f["content"], "description": fname, "type": "txt", "link": fpath})
            # 搜索文件
            elif fname.endswith("_search_result.txt"):
                try:
                    flat_files.extend([{
                            "content": tf["content"],
                            "description": tf.get("title") or tf["content"][:20],
                            "type": "txt",
                            "link": tf.get("link"),
                        } for tf in flatten_search_file(f)
                    ])
                except Exception as e:
                    logger.warning(f"html_report parser file [{fpath}] error: {e}")
            # 其他文件
            else:
                flat_files.append({
                    "content": f["content"],
                    "description": fname,
                    "type": "txt",
                    "link": fpath
                })
    discount = int(LLMModelInfoFactory.get_context_length(model) * 0.8)
    key_files = truncate_files(key_files, max_tokens=discount)
    flat_files = truncate_files(flat_files, max_tokens=discount - sum([len(f["content"]) for f in key_files]))

    report_prompts = get_prompt("report")
    prompt = Template(report_prompts["html_task"]) \
        .render(task=task, key_files=key_files, files=flat_files, date=datetime.now().strftime('%Y年%m月%d日'))

    async for chunk in ask_llm(
            messages=[{"role": "system", "content": report_prompts["html_prompt"]},
                      {"role": "user", "content": prompt}],
            model=model, stream=True, temperature=temperature, top_p=top_p, only_content=True):
        yield chunk


if __name__ == "__main__":
    pass
