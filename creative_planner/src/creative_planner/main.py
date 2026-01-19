"""
Creative Planner - Ponto de Entrada Principal.

Sistema multi-agente para transformar briefs de campanha
em pacotes criativos prontos para producao.
"""

import sys
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from creative_planner.models.inputs import (
    CampaignBrief,
    CampaignObjective,
    Platform,
    ProductionBudget,
    ToneOfVoice,
)
from creative_planner.flows import CreativePipelineFlow
from creative_planner.guardrails import validate_brief

console = Console()


def create_example_brief() -> CampaignBrief:
    """Cria um brief de exemplo para testes."""
    return CampaignBrief(
        # Campos obrigatorios
        objective=CampaignObjective.CONVERSION,
        product_name="FitApp Pro",
        product_description="""
        Aplicativo de fitness para treinos em casa. Oferece mais de 500 exercicios
        guiados por video, planos de treino personalizados por IA, e tracking de
        progresso com metricas detalhadas. Ideal para quem quer comecar a treinar
        sem ir a academia.
        """,
        target_audience="""
        Mulheres 25-40 anos, classe media, que querem comecar a treinar em casa.
        Motivacao: saude e bem-estar, nao necessariamente estetica. Pouco tempo
        disponivel, buscam praticidade. Familiarizadas com tecnologia.
        """,
        platforms=[Platform.INSTAGRAM_REELS, Platform.TIKTOK],
        production_budget=ProductionBudget.MEDIUM,
        timeline_days=7,
        # Contexto da marca
        brand_name="FitApp",
        brand_voice=ToneOfVoice.RELATABLE,
        brand_values=["Acessibilidade", "Empoderamento", "Praticidade"],
        # Guidelines
        approved_claims=[
            "Mais de 500 exercicios disponiveis",
            "Planos personalizados por IA",
            "Resultados visiveis em 30 dias com consistencia",
        ],
        words_to_use=["jornada", "seu ritmo", "em casa", "sem desculpas"],
        words_to_avoid=["facil", "rapido", "milagre", "emagrecer"],
        visual_guidelines="Cores vibrantes, ambiente caseiro acolhedor, diversidade de corpos",
        # Historico
        previous_winners="""
        Videos com depoimentos reais performaram bem. Hook de 'antes e depois'
        de rotina teve alto thumb-stop rate. CTAs com urgencia moderada
        funcionaram melhor que agressivos.
        """,
        previous_losers="""
        Videos muito produzidos pareceram 'de propaganda'. Tom muito fitness
        hardcore afastou o publico. Mencoes a dieta junto com exercicio
        geraram comentarios negativos.
        """,
        # Escopo
        num_scripts_requested=3,
        max_hook_variations=3,
        max_cta_variations=2,
        max_duration_seconds=60,
    )


def run_pipeline(brief: CampaignBrief) -> None:
    """Executa o pipeline completo."""
    console.print("\n")
    console.print(
        Panel.fit(
            "[bold blue]Creative Planner[/bold blue]\n"
            "[dim]Sistema Multi-Agente para Planejamento Criativo[/dim]",
            border_style="blue",
        )
    )

    # Validar brief
    console.print("\n[yellow]Validando brief...[/yellow]")
    validation = validate_brief(brief)

    if not validation.is_valid:
        console.print("[red]Brief invalido:[/red]")
        for issue in validation.errors:
            console.print(f"  [red]- {issue.field}: {issue.message}[/red]")
        return

    if validation.warnings:
        console.print("[yellow]Avisos:[/yellow]")
        for issue in validation.warnings:
            console.print(f"  [yellow]- {issue.field}: {issue.message}[/yellow]")

    console.print("[green]Brief validado com sucesso![/green]")

    # Informacoes do brief
    console.print("\n[bold]Brief da Campanha:[/bold]")
    console.print(f"  Produto: {brief.product_name}")
    console.print(f"  Objetivo: {brief.objective}")
    console.print(f"  Plataformas: {', '.join([str(p.value) for p in brief.platforms])}")
    console.print(f"  Scripts solicitados: {brief.num_scripts_requested}")

    # Confirmar execucao
    console.print("\n[bold yellow]Iniciando pipeline...[/bold yellow]")
    console.print("[dim]Isso pode levar alguns minutos dependendo da complexidade.[/dim]\n")

    try:
        # Criar e executar flow
        flow = CreativePipelineFlow(brief=brief)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Executando pipeline...", total=None)

            result = flow.kickoff()

            progress.update(task, description="Pipeline concluido!")

        # Mostrar resultado
        console.print("\n")
        console.print(
            Panel(
                f"[bold green]Pipeline Concluido![/bold green]\n\n"
                f"Resultado: {result}\n"
                f"Fase final: {flow.state.current_phase}\n"
                f"Status: {flow.state.status}",
                title="Resultado",
                border_style="green",
            )
        )

        # Mostrar logs
        if flow.state.logs:
            console.print("\n[bold]Logs de Execucao:[/bold]")
            for log in flow.state.logs[-10:]:  # Ultimos 10 logs
                console.print(f"  [dim]{log}[/dim]")

        # Mostrar erros se houver
        if flow.state.errors:
            console.print("\n[bold red]Erros Encontrados:[/bold red]")
            for error in flow.state.errors:
                console.print(f"  [red]- {error['phase']}: {error['error']}[/red]")

    except Exception as e:
        console.print(f"\n[bold red]Erro ao executar pipeline:[/bold red]")
        console.print(f"[red]{str(e)}[/red]")
        raise


def main() -> None:
    """Funcao principal."""
    console.print("[bold]Creative Planner - Iniciando...[/bold]\n")

    # Por enquanto, usar brief de exemplo
    # Em producao, receber via API/CLI
    brief = create_example_brief()

    try:
        run_pipeline(brief)
    except KeyboardInterrupt:
        console.print("\n[yellow]Pipeline interrompido pelo usuario.[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Erro fatal: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
