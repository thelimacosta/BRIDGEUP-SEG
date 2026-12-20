# Como Contribuir com o BRIDGEUP-SEG

Obrigado por ajudar a evoluir este laboratório de DevSecOps!

## Fluxo rápido
1. Escolha uma issue aberta (procure pela label `good first issue` se for sua primeira contribuição).
2. Faça um **fork** e crie uma branch a partir da `main`:
   `git checkout -b fix/issue-XX`
3. Faça a alteração e rode os testes locais:
   `& "THREAT-LEDGER\.venv\Scripts\python.exe" -m pytest -q`
4. Abra um **Pull Request** referenciando a issue (ex.: `Fixes #XX`).
5. Aguarde o **BridgeUp-Seg Bot** revisar o diff (ele sugere ajustes em formato *dry-run diff*, sem alterar nada automaticamente).
6. Após a revisão humana de @thelimacosta, seu PR será mergeado!

## Regras
- Nunca commite chaves de API, tokens ou senhas.
- Não modifique o baseline aprovado sem justificativa na descrição do PR.
