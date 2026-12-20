# Política de Segurança

## Reportando Vulnerabilidades
Se você encontrou uma falha de segurança real neste repositório ou na imagem `bridge_up_api`, **não abra uma Issue pública** com detalhes de exploração.

Em vez disso:
1. Utilize a aba **Security → Report a vulnerability** do repositório no GitHub (Security Advisories privados).
2. Inclua passos claros para reprodução, impacto estimado e, se possível, sugestão de correção.

## Governança (Human-in-the-Loop)
- Nenhum Pull Request é mergeado automaticamente na branch `main`.
- Toda revisão assistida por IA (Gemini) e toda varredura automática (Semgrep, Trivy, OWASP ZAP) servem como apoio à triagem; a aprovação final é sempre humana (`@thelimacosta`).
- Segredos e chaves de API nunca devem ser commitados no código — utilize **GitHub Secrets** (como `GEMINI_API_KEY`).
