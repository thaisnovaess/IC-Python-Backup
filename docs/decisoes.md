# Registro de decisões

Cada decisão técnica ou metodológica do projeto é registrada aqui: o que foi decidido, por quê e quais alternativas foram descartadas. Decisões novas entram no fim, com número sequencial.

## D001 — Migrar para a MediaPipe Tasks API (2026-12-08)

**Contexto.** O código usava `mp.solutions.hands`. Conferindo os pacotes oficiais do PyPI, essa API existe no `mediapipe 0.10.21` e não existe mais a partir do `0.10.30` (dez/2025), nem no `1.3.0` (dez/2026). Sem versão fixada, uma instalação nova falhava com `AttributeError: module 'mediapipe' has no attribute 'solutions'`.

**Decisão.** Usar a Tasks API (`mediapipe.tasks.python.vision.HandLandmarker`), em modo `VIDEO`, com `mediapipe==1.3.0`.

**Por quê.**
- É a API mantida; a antiga não recebe mais atualizações.
- Já fornece a lateralidade da mão (`handedness`), coordenadas em metros (`hand_world_landmarks`) e exige timestamps por frame, que serão usados na Etapa 2.

**Alternativa descartada.** Fixar `mediapipe==0.10.21`. Seria mais rápido, mas congelaria o projeto numa versão sem manutenção e numa faixa antiga de versões do Python.

**Consequências.**
- O modelo `hand_landmarker.task` não vem no pacote: é baixado por `scripts/baixar_modelo.py`, com verificação de SHA-256.
- O padrão da Tasks API é `num_hands=1`; o projeto usa 2, como antes.
- Os limiares de confiança continuam 0,5, como na versão anterior.
- Os landmarks da Tasks API e da API antiga vêm de modelos possivelmente diferentes. Dados coletados antes e depois desta mudança devem ser marcados como de origens diferentes (será feito na migração da Etapa 2).

## D002 — Salvar cada gravação numa única transação (2026-12-08)

**Contexto.** A versão anterior abria uma conexão e fazia um `commit` para cada ponto: 42 commits por frame com duas mãos.

**Decisão.** A gravação fica em memória e é salva de uma vez, ao apertar S (ou ESC durante a gravação), com `executemany` numa transação.

**Consequências.** Se der erro no meio, nada fica pela metade (rollback). Gravações sem nenhuma mão detectada não criam mais sinais vazios. Uma queda brusca do programa (sem passar pelo `finally`) perde a gravação em andamento, que tem poucos segundos.

**Esquema do banco.** Não mudou nesta etapa, para manter compatibilidade com os dados já coletados. `hand_id` continua sendo a ordem de detecção, não a lateralidade. Isso muda na Etapa 2.
