# Backlog EAP — GoJob: dependências, entregas e critérios de saída

**Regra de sequenciamento:** uma fase só passa se gates observáveis estiverem completos. Spikes podem correr paralelos quando não dependem de dados privados. Sem cronograma artificial, quantidade fixa de PRs ou cobrança de progressos fictícios. Cada item corresponde em geral a uma Issue GitHub vinculada a EAP; granularidade ajustável pelo planner com justificativa.

O [BACKLOG.json](BACKLOG.json) é o catálogo executável de tarefas, dependências e aceites. As tabelas históricas abaixo preservam o planejamento original. Nelas, `0.2.2` identifica a prova do runner com PR inofensivo. A EAP `0.2.2` do produto está descrita na seção de descoberta ao fim do documento. A divergência preexistente de `2.1.1` fica registrada: o onboarding depende de `0.2.1` no catálogo.

## P0 — gênese, recuperação e baseline (dependência para todas fases)
| EAP | Issue pretendida | Dependência | Critério verificável |
|---|---|---|---|
| 0.0.1 | Bootstrap mínimo de repositório público | nenhuma | Git main genesis, develop criado, AGENTS/docs/gates sem segredos; exceção documentada |
| 0.1.1 | Auditoria live do JobRadar legado | 0.0.1 | `BASELINE_CURRENT.md` com SHA/cmds, métricas reais, fonte por fonte, banco preservado e evidências |
| 0.1.2 | Auditoria do canal Brave/PPO e soluções existing-first | 0.0.1 | Matriz comparativa reproduzível MV3+NativeMessaging/CDP/Playwright/AutoApply/open-browser-use; decisão adiada até prova |
| 0.1.3 | Corpus de referência e labels independentes | 0.1.1 | Casos realistas e negativos ADIMAX/NORSUL, remoto/RJ, programas; matriz versionada sem dados sensíveis |
| 0.2.1 | Implementar harness MVP com GitHub checks | 0.0.1 | Agentes com funções distintas, context packets/hash, estados, revisão SHA-bound, recovery e provas adversariais |
| 0.2.2 | Exercitar runner com PR inofensivo | 0.2.1 | Issue/branch/commits/PR/comment/review/CI/merge/close e resume, sem forjar aprovação nativa |

## P1 — confiabilidade do radar (antes de aplicar automaticamente)
| EAP | Issue | Dependência | Critério verificável |
|---|---|---|---|
| 1.1.1 | Reproduzir e corrigir falsos positivos tech | 0.1.3 | ADIMAX/NORSUL rejeitados; suporte TI aceito; explicação por evidência |
| 1.1.2 | Filtro RJ/remoto Brasil e formação | 0.1.3 | matriz de geografia e conclusão 2027.2–2028.2; UNKNOWN não promovido |
| 1.2.1 | Auditoria e expansão de programas | 0.1.1, 0.1.3 | fontes atuais, dedupe de landing/programa e yield exclusivo; incluir programas válidos |
| 1.2.2 | Métricas/frescor/cobertura por source | 1.1.1, 1.2.1 | relatório por fonte com denominador e falhas; sem alegar 100% mercado |
| 1.3.1 | Gating de candidaturas `OPEN_CONFIRMED` | 1.1.2 | lead/UNKNOWN não habilita submeter; prova de liveness antes do efeito |

## P2 — candidato e plataformas
| EAP | Issue | Dependência | Critério |
|---|---|---|---|
| 2.1.1 | Candidate Profile local com proveniência | 0.2.2 | formulário de fatos e respostas aprovadas, versões, redaction, SQLite protegido |
| 2.1.2 | Platform Registry e inspeção de prontidão | 2.1.1 | cadastro, sessão, modelo ATS, currículo atualizado e capability por plataforma; dados não presumidos |
| 2.2.1 | Biblioteca 5–10 currículos versionados | 2.1.1 | selecionar perfil objetivo por família, provar ausência de informação inventada |

## P3 — executor local navegador (DRY-RUN até release gate)
| EAP | Issue | Dependência | Critério |
|---|---|---|---|
| 3.1.1 | Spike Brave MV3 + Native Messaging | 0.1.2 | protocolo tipado, origin allowlist, perfil/sessão isolados, fixture real; sem acesso a cookies |
| 3.1.2 | Seleção fundamentada de executor e adaptadores | 3.1.1 | relatório existing-first com prova de fluxo de pelo menos duas famílias de formulário |
| 3.2.1 | Application outbox e estados idempotentes | 2.1.2, 1.3.1 | SQLite transaction/recovery, `SUBMISSION_UNCERTAIN` sem replay |
| 3.2.2 | Preenchimento de formulários simples e anexos | 3.1.2, 3.2.1, 2.2.1 | fixtures/marcações DOM; nunca presumir sucesso por clique |
| 3.2.3 | ATS com cadastro próprio / formulários longos | 3.2.2 | campos aprovados, respostas guardadas, challenge handling, confirmação real/sandbox |
| 3.3.1 | Evidence & reconciliation | 3.2.3 | prova de submissão, detecção de duplicidade e inspeção de estado externo após timeout |

## P4 — Telegram e rollout
| EAP | Issue | Dependência | Critério |
|---|---|---|---|
| 4.1.1 | Telegram como exceção | 3.3.1 | `NEEDS_USER` com razão exata, sucessos somente consulta; rollout não quebra bot legado |
| 4.1.2 | Modo assistido supervisionado | 4.1.1 | amostra controlada sem erro de dados, interrupção segura, trilha de evidências |
| 4.2.1 | AUTO_SUBMIT por allowlist | 4.1.2 | autorização explícita, taxas por plataforma, kill switch, consentimento, prova de não replay |
| 4.2.2 | Relatório de resultados e feedback de recrutamento | 4.2.1 | submitted/unknown/needs-user/duplicados, entrevistas e rejeições com origem verificável |

## Critérios de stop/go
- De P0 para P1: nenhum arquivo sensível publicado; ambiente antigo preservado; runner provado num PR controlado.
- P1 para P3: corpus e métricas; filtro negativo passa; fonte `PARTIAL/UNKNOWN` não autoriza inscrever; arquitetura original mantida enquanto não houver motivo empiricamente fundamentado.
- P3 para P4: browser sandbox e profiles seguros; nenhuma submissão acidental; testes de timeout/duplicidade; approval e proofs de formulário; sem falsificar capacidade de plataforma.
- `AUTO_SUBMIT`: habilitação gradual após evidência ponta a ponta autorizada e kill switch; não inferir consentimento geral apenas dos currículos carregados.

## Adendo de tarefas obrigatórias para a revisão v2
| EAP | Trabalho | Dependências | Critério |
|---|---|---|---|
| 0.0.2 | Auditar código-fonte Xadrez v3.6.9 e buscar `orchestrator.py` local | 0.0.1 | relatório REUSE/ADAPT/REJECT com evidência de código, sem executar scripts históricos; `LEGACY_SOURCE_PARTIAL` se legado ausente |
| 0.1.4 | Congelar constituição, decisões e trilha objetivo→tarefa | 0.0.1 | decision ledger e context index com SHA e conflito identificado |
| 0.2.0 | Implementar supervisor mínimo e incident bundle | 0.0.2, 0.1.4 | supervisor independente sobrevive a crash forçado do runner; captura incident_id e evidência |
| 0.2.4 | Implementar reviewer estratégico S0/S1 | 0.1.4, 0.2.1 | PR tecnicamente correto mas desalinhado é reprovado por oráculo independente |
| 0.2.5 | Reparação autônoma de runner com canário e rollback | 0.2.0, 0.2.1, 0.2.4 | fault injection inicia repairer, PR, revisão por outro agente, gates e troca segura de versão |
| 0.2.6 | Medir throughput/estagnação/cota | 0.2.1 | métricas de caminho crítico, review rework, quota e tempo perdido; sem pacing artificial |

A tarefa `0.2.2` (PR inofensivo) continua prova útil de integração, mas **não certifica autonomia**. Para liberar execução desassistida prolongada, exigir ainda `0.2.0`, `0.2.4` e `0.2.5` com testes adversariais. `0.2.1` deve incluir suporte ao revisor estratégico e acoplamento ao supervisor por contrato, ainda que as implementações completas sejam tarefas separadas.

## EAP 0.2.2 do produto — design da descoberta pública

A proposta da EAP `90.540` dá ao núcleo de coleta migrado (`1.1.1` no catálogo) um design que pode ser concluído com a auditoria do JobRadar (`0.1.1`, Issue #1) e o corpus independente (`0.1.3`, Issue #4). Coleta, normalização, deduplicação e verificação pública produzem evidências antes da etapa de candidatura. A auditoria de programas registra que o manifesto MV3 e o host Native Messaging do PPO foram inspecionados e que o canal de interação com o navegador não fornece inventário de oportunidades. O design integrado continua em `0.2.1` e o spike Brave continua em `3.1.1`. A revisão técnica e estratégica deve avaliar a justificativa de forma independente e bloquear a separação se algum requisito obrigatório da descoberta exigir sessão autenticada, estado privado ou autorização do executor. [Linha de base](BASELINE_CURRENT.md) · [Auditoria de programas e ATS](AUDITORIA_PROGRAMAS_ATS.md#lacunas-e-custo-de-manutenção) · [Evidência Brave/PPO](PPO_BRAVE_EVIDENCE.md) · [Política de revisão](STRATEGIC_REVIEW.md)

### Alternativas a avaliar com as auditorias

| Alternativa | Evidência e lacuna | Manutenção, licença ou termos e riscos |
|---|---|---|
| Reaproveitar adaptadores e persistência local do JobRadar | Em 26/11/2026, `0.1.1` registrou 46 execuções de fontes em oito ciclos. A Gupy MCP teve 7/7 coletas com resultado, enquanto a Gupy direta teve 7/7 falhas HTTP 404. A última coleta de Freehire teve 247 rejeições. `radar/cycle.py` preserva o checkpoint em lote truncado bem-sucedido. | Inventariar o trabalho de manter paginação, esquemas e cadência por fonte. Comparar as regras de retomada e o detector de zero anômalo com lotes completos e degradados. A licença do legado segue sem identificação. Confirmar permissão antes de incorporar código e validar termos e limites de cada fonte. [Baseline](BASELINE_CURRENT.md#inventário-e-saúde-observada) |
| Adaptar o monitor e a verificação de detalhes existentes | A auditoria `0.1.3` registra links de campanha fora do padrão `/jobs/` do coletor 99jobs, um redirecionamento no índice Eureca e verificadores por ID em Greenhouse e Lever. Medir se as rotas de campanha, universidade e edital recuperam o ID ou a edição e o detalhe oficial. | HTML, PDF, redirecionamentos e mudanças sazonais exigem manutenção por rota. Na EAP `0.2.2`, investigar se algum verificador legado de Greenhouse ou Lever infere abertura a partir de HTTP 200 por si só. Vincular a conclusão a um trecho versionado de `radar/verify.py` ou a uma reprodução sintética rastreável que compare respostas HTTP 200 com e sem sinal atual de inscrição para o mesmo ID. Incluir bancos e etapas entre os controles negativos. Aplicam-se a pendência de licença do legado e a checagem dos termos de acesso e retenção por domínio. [Auditoria](AUDITORIA_PROGRAMAS_ATS.md#lacunas-e-custo-de-manutenção) |
| Complementar com listagens públicas oficiais de portais conhecidos | Greenhouse Job Board e Lever Postings documentam listagens por portal. `0.1.3` registra falhas de consulta ao vivo e ausência de evidência de captura por ID pelos adaptadores. Ashby e SmartRecruiters têm interfaces documentadas, sem caso no recorte verificado na sondagem. | Comparar um conjunto pequeno e declarado de portais com os adaptadores e o monitor existentes. Medir custo de cadastrar portais e manter paginação, quotas e esquemas. Conferir licença de dependências e termos de acesso e retenção por fonte antes de adotar. [Auditoria](AUDITORIA_PROGRAMAS_ATS.md#lacunas-e-custo-de-manutenção) · [Greenhouse Job Board API](https://docs.greenhouse.io/job-board) · [Lever Postings API](https://github.com/lever/postings-api) |

Priorizar a avaliação incremental do JobRadar e do monitor existentes. Justificar qualquer complemento com ganho de IDs elegíveis ou de frescor demonstrado na mesma janela e custo de manutenção medido. No corpus de `0.1.3`, com corte de 26/11 e revalidação em 28/11, há 26 IDs, 25 com detalhe público, sete no recorte de TI, geografia e tipo, e três com janela vigente nesse recorte (`icatu-2027-1`, `petros-12891329`, `blip-tech-ai-2027`). Das seis edições de verão, zero reuniram os critérios do recorte vigente. A Blip é o único ID vigente incremental sobre as famílias legadas na amostra. A atribuição à rota Empregador usa as incidências confirmadas. Se a Ada for confirmada para a mesma edição no corte, o crédito incremental passa à rota Outros ATS e portais de seleção, com os mesmos três IDs na união. Essas contagens medem presença pública na amostra. Aferição ao vivo das listagens consultadas e recall por adaptador seguem bloqueados sem respostas HTTP e capturas reconciliadas, respectivamente. [Auditoria e cálculo por rota](AUDITORIA_PROGRAMAS_ATS.md#retorno-marginal-observado) · [Corpus por ID e fonte](CORPUS_PROGRAMAS_ATS_2026-11-26.csv)

### Migração reversível

1. Ensaiar com SQLite novo e isolado e fixtures públicas ou sintéticas. Isolar configurações, fila, checkpoints, logs e notificações de teste. Manter a instalação operacional em execução com seu SQLite, checkpoints e bot. O `--dry-run` do CLI legado ainda persiste dados. Usar os registros agregados da auditoria como referência inicial. [Preservação do legado](BASELINE_CURRENT.md#preservação-e-reprodução)
2. Definir início, fim e fuso de uma janela comum, versões dos adaptadores e corpus. Em comparação paralela autorizada, reconciliar cada fonte por ID ou edição com evidência oficial. Relatar diferenças de captura, cobertura do corpus, tempo até detecção, rejeições e falhas. Contar IDs elegíveis encontrados sobre IDs elegíveis do corpus da janela para recall, com denominador zero declarado incalculável. Documentar critérios de paridade ou melhora antes do ensaio, mantendo visíveis as perdas e lacunas de medição por fonte.
3. Interromper diante de escrita fora do isolamento, notificação de produção, perda ou avanço indevido de checkpoint, duplicação, promoção indevida de elegibilidade ou de abertura, ou regressão de fonte sem explicação sustentada. Demonstrar recuperação por reprocessamento idempotente e reversão desligando a execução nova e retornando ao caminho legado intacto. Verificar SQLite e checkpoints com fronteiras de escrita e estado isolado, e a preservação do bot pela ausência de troca de configuração, credencial ou roteamento. Para a comparação operacional, usar evidência autorizada da continuidade do legado, com estado e eventos agregados e sanitizados. Os ensaios de recuperação usam SQLite isolado, sem abrir a base real.

### Interface entre radar e candidatura

| Fronteira | Conteúdo e regra |
|---|---|
| Oportunidade publicada pelo radar e consumida pela triagem da candidatura | Identidade canônica estável, tipo e ID público qualificado pela fonte ou identificação da edição. Preservar aliases, rotas, URLs oficiais e origens da descoberta, com valor, fonte, URL, horário de observação e razão de confiança ou conflito por campo. Consumidores devem tolerar ausência documentada e rejeitar versões incompatíveis sem efeito de candidatura. |
| Identidade e deduplicação | Mesclar somente com prova de identidade da mesma vaga ou edição. Preservar aliases e evidências por fonte. Manter trilhas, local e requisitos vinculados à mesma oferta. Sem vínculo suficiente, conservar registros separados e sinalizar ambiguidade à triagem. A deduplicação de oportunidades fornece identidade à candidatura, que controla a idempotência do envio. |
| Filtros da descoberta | Entregar fatos públicos e, quando houver preferências autorizadas, resultado e razão por área, senioridade, modalidade, geografia e formação aplicável. Exigir evidência de abrangência para trabalho remoto e aplicar estados configurados a híbrido e presencial. Distinguir requisito de preferência ou incentivo. Se a evidência necessária estiver ausente, em conflito ou vencida, a dimensão fica indeterminada até revalidação. Preservar a configuração flexível e usar somente dados autorizados na avaliação local. |
| Liveness | Informar estado, motivo, evidência oficial, horário e validade da observação. Definir validade por fonte e tipo de prova. Exigir sinal atual referente à mesma oportunidade para `OPEN_CONFIRMED` e revalidar antes de qualquer efeito. Lead, janela editorial, formulário visível, evidência expirada e abertura incerta são insuficientes para habilitar envio. Manter divergências observadas, mesmo quando todas as datas sustentem o mesmo estado de encerramento. |
| Segurança e efeito | Limitar a descoberta a leitura pública permitida, com escopo de domínios e redirecionamentos verificados. O contrato e os logs do radar carregam evidência pública, sem dados pessoais, respostas, diversidade, currículos, credenciais ou cookies. A candidatura verifica domínio, autorização, consentimento específico e prontidão de plataforma. Ela registra intenção durável, exige comprovante oficial para confirmar o envio e mantém `SUBMISSION_UNCERTAIN` sem replay, com reconciliação e exceções explicadas no Telegram conforme os gates vigentes. |

[Arquitetura](ARCHITECTURE.md) · [Experiência](USER_EXPERIENCE.md) · [Segurança](SECURITY_POLICY.md) · [Decisões confirmadas](DECISION_LEDGER.md)

### Critérios adversariais do design

| Falha plausível | Critério verificável |
|---|---|
| Sinais soltos promovem ofertas indevidas | Para um perfil sintético de TI, ADIMAX CIEE `6299518` e NORSUL Gupy `12924593` falham por área, mesmo com a janela vigente da NORSUL no corte. Suporte Técnico é controle positivo de área. Gaudium `12884181` não prova remoto Brasil. CCEE `12665402` tem modalidade em conflito. A trilha de TI da Tenda em SP não herda a localização da oferta de Obras no RJ. Petros `12891329` e `blip-tech-ai-2027` são controles das dimensões públicas comprovadas. Exercitar residência e formação configuradas com fixtures sintéticas, distinguindo incentivo na Petros de requisito na TIM e preservando a ausência de diversidade sem inferir ou preencher. [Canários](BASELINE_CURRENT.md#filtros-e-canários) · [Corpus](CORPUS_PROGRAMAS_ATS_2026-11-26.csv) |
| Identidade confundida com campanha, etapa ou aparência de abertura | Icatu conta como uma edição com evidências da 99jobs e do empregador. PRIO regular e PRIO Summer conservam identidades distintas. Stone `8014402003` é etapa. Opportunity `12463497` fica encerrada no corte com prazo exato em conflito. Sezzle `7541130003` mantém abertura indeterminada diante do formulário visível sem prova suficiente. [Auditoria](AUDITORIA_PROGRAMAS_ATS.md#retorno-marginal-observado) |
| Fonte degrada ou lote é repetido | Exercitar HTTP 404/403/429, timeout, resposta vazia ambígua, paginação truncada e quebra de esquema. Verificar razão e estado, sem perda de dados válidos nem avanço do último checkpoint completo. Um lote degradado não prova saúde nem abertura. Interromper entre persistência e checkpoint e repetir ou reordenar o lote em SQLite isolado. A retomada preserva identidades e proveniências sem duplicação. HTTP 429 em Vagas.com e zero falsamente saudável em Gupy MCP são riscos de código na auditoria, sem ocorrência observada na amostra. [Baseline](BASELINE_CURRENT.md#falhas-e-hipóteses-verificadas) |
| Métrica mascara alteração de identidade ou de rota | Conferir conjuntos por ID contra publicações e rótulos independentes. Permutar linhas preserva conjuntos e contagens. Inverter Empregador e Institucional muda o crédito incremental da Quantum e preserva união e exclusividades. Troca de IDs ou rótulos que conserve totais deve falhar. O card da Ada exige vínculo com a edição e presença no corte para contar como rota confirmada. [Cálculo por rota](AUDITORIA_PROGRAMAS_ATS.md#retorno-marginal-observado) |
| Evidência pública aciona efeito indevido | Com fixtures, destino fora do escopo, evidência de abertura vencida ou falta de consentimento impedem envio. Simular queda após efeito incerto no executor e verificar intenção preservada, ausência de replay e confirmação condicionada a recibo oficial. A descoberta permanece sem efeitos de candidatura e sem dados privados na saída ou nos logs. [Política de testes](TESTING_POLICY.md) · [Segurança](SECURITY_POLICY.md) |

### Dependências e integração

No catálogo, `0.2.2` depende diretamente de `0.1.1` e `0.1.3`. `1.1.1` passa a depender diretamente de `0.2.2`, com fecho transitivo `{0.1.1, 0.1.3, 0.2.2}`. O fecho do spike `3.1.1` permanece igual. O rollout `4.2.1` conserva as dependências diretas `1.2.1`, `1.3.1`, `3.2.1`, `3.3.1` e `4.1.1`, e passa de 14 para 15 pré-requisitos transitivos ao acrescentar somente `0.2.2`. Permanecem exigidos todos os gates originais de rollout. A integração desta proposta exige PR, pareceres técnico e estratégico independentes vinculados aos SHAs exatos de HEAD e base e CI bem-sucedida para o HEAD revisado. [Catálogo executável](BACKLOG.json) · [Política de revisão](STRATEGIC_REVIEW.md)
