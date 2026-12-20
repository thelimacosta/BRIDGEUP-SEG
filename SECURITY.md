# Política de Segurança

A segurança do **BRIDGEUP-SEG** é levada a sério — inclusive porque este é um laboratório de DevSecOps.

## Como reportar uma vulnerabilidade
Se você encontrar uma falha real no código, nos workflows ou em algum segredo exposto:
1. **Não** abra uma issue pública com detalhes exploráveis.
2. Utilize a aba **Security → Advisories → Report a vulnerability** deste repositório (ou entre em contato diretamente com `@thelimacosta`).
3. Descreva o impacto, os passos para reproduzir e, se possível, uma sugestão de correção.

## Governança do repositório
- Todo merge na `main` exige revisão humana (*Human-in-the-Loop*).
- O baseline de regressão só é atualizado manualmente (`--write`).
- Segredos são gerenciados exclusivamente via **GitHub Secrets**.
- Os workflows executam SAST (Semgrep), Container Scan (Trivy), DAST (OWASP ZAP), Secret Scanning (Gitleaks) e geração de SBOM.
