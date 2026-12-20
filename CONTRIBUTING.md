# Como Contribuir com o BRIDGEUP-SEG

Obrigado por ajudar a evoluir este ecossistema de SecOps!

## Fluxo de Contribuição
1. Escolha uma das [Issues abertas](https://github.com/thelimacosta/BRIDGEUP-SEG/issues) (se for sua primeira contribuição, procure pela label `good first issue`).
2. Faça um **fork** do repositório e crie uma branch para a sua mudança:
   `git checkout -b fix/issue-numero`
3. Faça suas alterações e teste localmente (sintaxe Python, pipeline ou Docker, conforme o caso).
4. Abra um **Pull Request** para a branch `main` referenciando a issue (ex.: `Fixes #38`).
5. Aguarde a **revisão automática (Gemini + Trivy)** no próprio PR — ela vai indicar o que está bom e o que precisa ajustar.
6. Após a validação final de **`@thelimacosta`**, seu PR será aprovado e mergeado.

## Configuração Opcional em Forks
Para que o bot de triagem e revisão funcione no seu fork, crie o secret `GEMINI_API_KEY` em **Settings → Secrets and variables → Actions**.

## Boas Práticas
- Nunca faça commit de tokens, chaves de API ou credenciais.
- Mantenha os PRs pequenos e focados em um único problema ou melhoria.
- Não modifique manualmente `docs/dashboard.png` se estiver alterando apenas código — o workflow automático atualiza o gráfico quando `THREAT-LEDGER/data/cyber.db` muda.
