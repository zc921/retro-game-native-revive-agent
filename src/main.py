"""
EtroGame Native Revive Agent - CLI入口

使用方式:
    python -m etro_agent "魂斗罗" --platform FC
    python -m etro_agent "超级马里奥" --platform FC --mod "增加无限生命"
"""

import sys
import asyncio
import logging
from pathlib import Path
from typing import Optional, List

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from src.core.config import ConfigManager
from src.core.models import Platform, ProjectConfig, GameInfo
from src.core.pipeline import PipelineEngine


console = Console()
logger = logging.getLogger(__name__)


BANNER = """
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   ███████╗████████╗██████╗  ██████╗                          ║
║   ██╔════╝╚══██╔══╝██╔══██╗██╔═══██╗                        ║
║   █████╗     ██║   ██████╔╝██║   ██║                        ║
║   ██╔══╝     ██║   ██╔══██╗██║   ██║                        ║
║   ███████╗   ██║   ██║  ██║╚██████╔╝                        ║
║   ╚══════╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝                        ║
║                                                               ║
║   EtroGame Native Revive Agent                                ║
║   经典老游戏原生复刻多智能体系统                                ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""


PLATFORM_MAP = {
    "FC": Platform.FC,
    "NES": Platform.FC,
    "SFC": Platform.SFC,
    "SNES": Platform.SFC,
    "GBA": Platform.GBA,
    "GB": Platform.GB,
    "GBC": Platform.GBC,
    "MD": Platform.MD,
    "GENESIS": Platform.MD,
    "PS1": Platform.PS1,
    "DOS": Platform.DOS,
    "ANDROID": Platform.ANDROID_OLD,
    "JAVAME": Platform.JAVA_ME,
    "J2ME": Platform.JAVA_ME,
}


@click.command()
@click.argument("game_name")
@click.option("--platform", "-p", required=True, help="原版游戏平台 (FC/SFC/GBA/GB/GBC/MD/PS1/DOS/ANDROID/JAVAME)")
@click.option("--mod", "-m", multiple=True, help="自定义修改需求 (可多次指定)")
@click.option("--output", "-o", default="./output", help="输出目录")
@click.option("--config", "-c", default=None, help="配置文件路径")
@click.option("--verbose", "-v", is_flag=True, help="详细输出")
@click.option("--dry-run", is_flag=True, help="仅解析需求，不执行")
def main(
    game_name: str,
    platform: str,
    mod: tuple,
    output: str,
    config: Optional[str],
    verbose: bool,
    dry_run: bool,
):
    """EtroGame Native Revive Agent - 经典老游戏原生复刻系统
    
    示例:
        python -m etro_agent "魂斗罗" --platform FC
        python -m etro_agent "超级马里奥" --platform FC --mod "增加无限生命"
    """
    console.print(BANNER, style="bold cyan")
    
    log_level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    )
    
    platform_upper = platform.upper()
    if platform_upper not in PLATFORM_MAP:
        console.print(f"[red]错误: 不支持的平台 '{platform}'[/red]")
        console.print(f"支持的平台: {', '.join(PLATFORM_MAP.keys())}")
        sys.exit(1)
    
    platform_enum = PLATFORM_MAP[platform_upper]
    
    game_info = GameInfo(
        name=game_name,
        platform=platform_enum,
    )
    
    project_config = ProjectConfig(
        game_info=game_info,
        mods=list(mod),
        output_dir=output,
    )
    
    console.print(Panel(
        f"游戏名称: [bold]{game_name}[/bold]\n"
        f"原版平台: [bold]{platform_upper}[/bold]\n"
        f"自定义修改: [bold]{', '.join(mod) if mod else '无'}[/bold]\n"
        f"输出目录: [bold]{output}[/bold]",
        title="[bold green]复刻任务信息[/bold green]",
        border_style="green",
    ))
    
    if dry_run:
        console.print("[yellow]DRY RUN 模式: 仅解析需求，不执行复刻[/yellow]")
        return
    
    console.print("\n[bold cyan]开始执行复刻流程...[/bold cyan]\n")
    
    try:
        result = asyncio.run(_run_pipeline(project_config))
        
        if result.get("status") == "success":
            console.print(Panel(
                "[bold green]复刻完成！[/bold green]\n\n"
                f"APK路径: {result.get('artifacts', {}).get('apk_path', 'N/A')}\n"
                f"源码路径: {result.get('artifacts', {}).get('source_path', 'N/A')}\n"
                f"文档路径: {result.get('artifacts', {}).get('docs_path', 'N/A')}",
                title="[bold green]交付成功[/bold green]",
                border_style="green",
            ))
        else:
            console.print(Panel(
                f"[bold red]复刻失败[/bold red]\n\n"
                f"错误: {result.get('error', '未知错误')}",
                title="[bold red]执行失败[/bold red]",
                border_style="red",
            ))
            sys.exit(1)
    
    except KeyboardInterrupt:
        console.print("\n[yellow]用户取消操作[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]系统错误: {e}[/red]")
        logger.exception("Pipeline执行异常")
        sys.exit(1)


async def _run_pipeline(config: ProjectConfig) -> dict:
    """执行Pipeline"""
    engine = PipelineEngine(config)
    return await engine.execute()


def cli():
    """CLI入口点"""
    main()


if __name__ == "__main__":
    cli()
