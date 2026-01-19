"""
Debate Crews - Crews Hierarquicas para Debates Estruturados.

4 debates com Creative Director como manager:
1. DiagnosticDebateCrew - Debate 1: Diagnostico Inicial
2. StrategyDebateCrew - Debate 2: Direcao Estrategica
3. VariationsDebateCrew - Debate 3: Variacoes e Testes
4. FinalReviewDebateCrew - Debate 4: Revisao Final

Utiliza knowledge_sources nativas do CrewAI para fornecer contexto.
"""

from crewai import Agent, Crew, Task, Process

from creative_planner.crews.base import crew_config
from creative_planner.config.llm_config import get_llm_for_role
from creative_planner.knowledge import get_all_knowledge_sources


class DiagnosticDebateCrew:
    """
    Crew de Debate 1 - Diagnostico Inicial.

    Participantes: Trend Hunter, Competitive Analyst, Data Analyst
    Manager: Creative Director

    Questao Central: "Qual e o contexto real em que vamos operar?"
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_creative_director(self) -> Agent:
        """Cria o manager Creative Director."""
        config = self.agents_config["creative_director"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_director"),
            verbose=True,
        )

    def _create_trend_hunter(self) -> Agent:
        """Cria o agente Trend Hunter."""
        config = self.agents_config["trend_hunter"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("trend_hunter"),
                        verbose=True,
        )

    def _create_competitive_analyst(self) -> Agent:
        """Cria o agente Competitive Analyst."""
        config = self.agents_config["competitive_analyst"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("competitive_analyst"),
                        verbose=True,
        )

    def _create_data_analyst(self) -> Agent:
        """Cria o agente Data Analyst."""
        config = self.agents_config["data_analyst"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("data_analyst"),
                        verbose=True,
        )

    def _create_trend_perspective_task(self, agent: Agent, inputs: dict) -> Task:
        """Cria task de perspectiva do Trend Hunter."""
        config = self.tasks_config["debate1_trend_perspective_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
        )

    def _create_competitive_perspective_task(
        self, agent: Agent, inputs: dict, context: list[Task]
    ) -> Task:
        """Cria task de perspectiva do Competitive Analyst."""
        config = self.tasks_config["debate1_competitive_perspective_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
            context=context,
        )

    def _create_data_perspective_task(
        self, agent: Agent, inputs: dict, context: list[Task]
    ) -> Task:
        """Cria task de perspectiva do Data Analyst."""
        config = self.tasks_config["debate1_data_perspective_task"]
        return Task(
            description=config["description"].format(**inputs),
            expected_output=config["expected_output"],
            agent=agent,
            context=context,
        )

    def create_crew(self, inputs: dict) -> Crew:
        """Cria a crew de debate diagnostico (hierarquica)."""
        # Manager
        director = self._create_creative_director()

        # Participantes do debate
        trend_hunter = self._create_trend_hunter()
        competitive_analyst = self._create_competitive_analyst()
        data_analyst = self._create_data_analyst()

        # Tasks com contexto encadeado
        trend_task = self._create_trend_perspective_task(trend_hunter, inputs)
        competitive_task = self._create_competitive_perspective_task(
            competitive_analyst, inputs, context=[trend_task]
        )
        data_task = self._create_data_perspective_task(
            data_analyst, inputs, context=[trend_task, competitive_task]
        )

        return Crew(
            agents=[trend_hunter, competitive_analyst, data_analyst],
            tasks=[trend_task, competitive_task, data_task],
            manager_agent=director,
            process=Process.hierarchical,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa o debate de diagnostico."""
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        return {
            "diagnostic_synthesis": result.raw,
            "perspectives": {
                "trend": result.tasks_output[0].raw if len(result.tasks_output) > 0 else "",
                "competitive": result.tasks_output[1].raw if len(result.tasks_output) > 1 else "",
                "data": result.tasks_output[2].raw if len(result.tasks_output) > 2 else "",
            },
        }


class StrategyDebateCrew:
    """
    Crew de Debate 2 - Direcao Estrategica.

    Participantes: Creative Strategist, Copywriter, Visual Storyteller
    Manager: Creative Director

    Questao Central: "Qual abordagem criativa vamos perseguir?"
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_creative_director(self) -> Agent:
        """Cria o manager Creative Director."""
        config = self.agents_config["creative_director"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_director"),
            verbose=True,
        )

    def _create_creative_strategist(self) -> Agent:
        """Cria o agente Creative Strategist."""
        config = self.agents_config["creative_strategist"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_strategist"),
                        verbose=True,
        )

    def _create_copywriter(self) -> Agent:
        """Cria o agente Copywriter."""
        config = self.agents_config["copywriter"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("copywriter"),
                        verbose=True,
        )

    def _create_visual_storyteller(self) -> Agent:
        """Cria o agente Visual Storyteller."""
        config = self.agents_config["visual_storyteller"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("visual_storyteller"),
                        verbose=True,
        )

    def create_crew(self, inputs: dict) -> Crew:
        """Cria a crew de debate estrategico (hierarquica)."""
        # Manager
        director = self._create_creative_director()

        # Participantes do debate
        strategist = self._create_creative_strategist()
        copywriter = self._create_copywriter()
        visual = self._create_visual_storyteller()

        # Task de debate estrategico
        debate_task = Task(
            description=f"""
            DEBATE DE DIRECAO ESTRATEGICA

            Contexto do Projeto:
            {inputs.get('project_context', 'N/A')}

            Direcoes Estrategicas Propostas:
            {inputs.get('strategic_directions', 'N/A')}

            Cada participante deve:
            1. Avaliar as direcoes propostas sob sua perspectiva
            2. Identificar oportunidades e riscos
            3. Propor ajustes ou alternativas
            4. Defender sua posicao com argumentos

            Tensoes a explorar:
            - Strategist: clareza de mensagem vs liberdade criativa
            - Copywriter: emocao vs estrutura
            - Visual Storyteller: show dont tell vs producao viavel

            O Creative Director sintetizara as perspectivas e tomara a decisao final.
            """,
            expected_output="""
            Sintese do debate contendo:
            1. Direcao estrategica escolhida
            2. Racional da decisao
            3. Pontos de consenso
            4. Pontos de divergencia (voto vencido documentado)
            5. Proximos passos
            """,
            agent=strategist,
        )

        return Crew(
            agents=[strategist, copywriter, visual],
            tasks=[debate_task],
            manager_agent=director,
            process=Process.hierarchical,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa o debate de estrategia."""
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        return {
            "strategy_debate_result": result.raw,
        }


class VariationsDebateCrew:
    """
    Crew de Debate 3 - Variacoes e Testes.

    Participantes: Creative Strategist, Copywriter, Data Analyst
    Manager: Creative Director

    Questao Central: "Quais variacoes realmente testam hipoteses diferentes?"
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_creative_director(self) -> Agent:
        """Cria o manager Creative Director."""
        config = self.agents_config["creative_director"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_director"),
            verbose=True,
        )

    def _create_creative_strategist(self) -> Agent:
        """Cria o agente Creative Strategist."""
        config = self.agents_config["creative_strategist"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_strategist"),
                        verbose=True,
        )

    def _create_copywriter(self) -> Agent:
        """Cria o agente Copywriter."""
        config = self.agents_config["copywriter"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("copywriter"),
                        verbose=True,
        )

    def _create_data_analyst(self) -> Agent:
        """Cria o agente Data Analyst."""
        config = self.agents_config["data_analyst"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("data_analyst"),
                        verbose=True,
        )

    def create_crew(self, inputs: dict) -> Crew:
        """Cria a crew de debate de variacoes (hierarquica)."""
        # Manager
        director = self._create_creative_director()

        # Participantes do debate
        strategist = self._create_creative_strategist()
        copywriter = self._create_copywriter()
        data_analyst = self._create_data_analyst()

        # Task de debate de variacoes
        debate_task = Task(
            description=f"""
            DEBATE DE VARIACOES E TESTES

            Roteiros Criados:
            {inputs.get('scripts', 'N/A')}

            Variacoes de Gancho:
            {inputs.get('hook_variations', 'N/A')}

            Variacoes de CTA:
            {inputs.get('cta_variations', 'N/A')}

            Storyboards:
            {inputs.get('storyboards', 'N/A')}

            Cada participante deve avaliar:
            - Strategist: As variacoes testam angulos genuinamente diferentes?
            - Copywriter: As variacoes sao distintas ou apenas cosmeticas?
            - Data Analyst: Conseguimos isolar variaveis? Temos volume para significancia?

            Criterios para cada variacao aprovada:
            1. Hipotese clara e testavel
            2. Variavel isolada
            3. KPI definido
            """,
            expected_output="""
            Resultado do debate contendo:
            1. Variacoes aprovadas para teste
            2. Variacoes rejeitadas (com justificativa)
            3. Hipoteses refinadas
            4. Recomendacao de priorizacao
            5. Alertas sobre volume/significancia estatistica
            """,
            agent=strategist,
        )

        return Crew(
            agents=[strategist, copywriter, data_analyst],
            tasks=[debate_task],
            manager_agent=director,
            process=Process.hierarchical,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa o debate de variacoes."""
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        return {
            "variations_debate_result": result.raw,
        }


class FinalReviewDebateCrew:
    """
    Crew de Debate 4 - Revisao Final.

    Participantes: TODOS os especialistas + QA Guardian em destaque
    Manager: Creative Director

    Questao Central: "Isso esta pronto para producao?"

    Regras do Debate (CLAUDE.md):
    1. Cada agente DEVE defender sua perspectiva
    2. Divergencia e documentada
    3. Debates tem timebox
    4. Nenhuma ideia morre sem defesa
    5. O objetivo e a melhor solucao, nao "ter razao"
    """

    def __init__(self):
        self.agents_config = crew_config.agents_config
        self.tasks_config = crew_config.tasks_config

    def _create_creative_director(self) -> Agent:
        """Cria o manager Creative Director."""
        config = self.agents_config["creative_director"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_director"),
            verbose=True,
        )

    def _create_qa_guardian(self) -> Agent:
        """Cria o agente QA Guardian."""
        config = self.agents_config["qa_guardian"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("qa_guardian"),
                        verbose=True,
        )

    def _create_creative_strategist(self) -> Agent:
        """Cria o agente Creative Strategist."""
        config = self.agents_config["creative_strategist"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("creative_strategist"),
                        verbose=True,
        )

    def _create_copywriter(self) -> Agent:
        """Cria o agente Copywriter."""
        config = self.agents_config["copywriter"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("copywriter"),
                        verbose=True,
        )

    def _create_visual_storyteller(self) -> Agent:
        """Cria o agente Visual Storyteller."""
        config = self.agents_config["visual_storyteller"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("visual_storyteller"),
                        verbose=True,
        )

    def _create_trend_hunter(self) -> Agent:
        """Cria o agente Trend Hunter."""
        config = self.agents_config["trend_hunter"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("trend_hunter"),
                        verbose=True,
        )

    def _create_competitive_analyst(self) -> Agent:
        """Cria o agente Competitive Analyst."""
        config = self.agents_config["competitive_analyst"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("competitive_analyst"),
                        verbose=True,
        )

    def _create_data_analyst(self) -> Agent:
        """Cria o agente Data Analyst."""
        config = self.agents_config["data_analyst"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=get_llm_for_role("data_analyst"),
                        verbose=True,
        )

    def create_crew(self, inputs: dict) -> Crew:
        """Cria a crew de revisao final (hierarquica) com TODOS os especialistas."""
        # Manager
        director = self._create_creative_director()

        # TODOS os participantes - QA Guardian em destaque (primeiro na lista)
        qa_guardian = self._create_qa_guardian()
        strategist = self._create_creative_strategist()
        copywriter = self._create_copywriter()
        visual_storyteller = self._create_visual_storyteller()
        trend_hunter = self._create_trend_hunter()
        competitive_analyst = self._create_competitive_analyst()
        data_analyst = self._create_data_analyst()

        # Task de revisao final
        review_task = Task(
            description=f"""
            REVISAO FINAL PARA PRODUCAO

            REGRAS DO DEBATE:
            1. Cada agente DEVE defender sua perspectiva - consenso facil e suspeito
            2. Divergencia sera documentada - se nao houver consenso, o voto vencido sera registrado
            3. Nenhuma ideia morre sem defesa - quem propos tem direito de argumentar
            4. O objetivo e a melhor solucao, nao "ter razao"

            QA Report:
            {inputs.get('qa_report', 'N/A')}

            Pacote Completo para Revisao:
            - Roteiros: {inputs.get('scripts_count', 0)} roteiros
            - Storyboards: {inputs.get('storyboards_count', 0)} storyboards
            - Matriz de Testes: {inputs.get('testing_matrix', 'N/A')}

            Flags de QA Identificados:
            {inputs.get('qa_flags', 'Nenhum flag identificado')}

            O QA Guardian apresenta os flags. O grupo debate:
            1. E um risco real ou conservadorismo excessivo?
            2. Se e risco, como mitigar sem perder a ideia?
            3. Se nao ha solucao, a ideia morre ou pivota?

            Cada participante deve dar seu parecer:
            - QA Guardian: Riscos e compliance
            - Creative Strategist: Alinhamento estrategico
            - Copywriter: Qualidade de copy e mensagem
            - Visual Storyteller: Viabilidade visual e producao
            - Trend Hunter: Relevancia com tendencias atuais
            - Competitive Analyst: Posicionamento vs competidores
            - Data Analyst: Potencial de performance baseado em historico
            """,
            expected_output="""
            Decisao final contendo:
            1. Status: APROVADO / APROVADO COM RESSALVAS / REQUER REVISAO
            2. Parecer de cada especialista (resumo)
            3. Flags resolvidos (como)
            4. Flags aceitos (risco assumido)
            5. Pontos de divergencia (voto vencido documentado)
            6. Ajustes obrigatorios antes de producao
            7. Recomendacoes para proxima iteracao
            8. Assinatura do Creative Director com justificativa da decisao
            """,
            agent=qa_guardian,
        )

        return Crew(
            agents=[
                qa_guardian,        # Em destaque
                strategist,
                copywriter,
                visual_storyteller,
                trend_hunter,
                competitive_analyst,
                data_analyst,
            ],
            tasks=[review_task],
            manager_agent=director,
            process=Process.hierarchical,
            knowledge_sources=get_all_knowledge_sources(),
            verbose=True,
        )

    def kickoff(self, inputs: dict) -> dict:
        """Executa a revisao final."""
        crew = self.create_crew(inputs)
        result = crew.kickoff()

        return {
            "final_review_result": result.raw,
            "ready_for_production": "APROVADO" in result.raw.upper(),
        }
