# Design: somente-leitura-mcp

## Identidade: sala de leitura em papel e musgo

Sala de leitura onde se consulta sem riscar o livro: trilho lateral verde musgo escuro com texto vertical e selo circular, folha creme pautada como papel de registro, título serifado DejaVu Serif, ferrugem como cor de recusa e marca, seções numeradas e camadas em linhas de livro-caixa. Estrutura própria, diferente de cartão central genérico: a página é uma folha ao lado do trilho. Tokens versionados em `docs/styles.css`: `--papel #f6f0e2`, `--folha #fffaf0`, `--tinta #22302a`, `--musgo #1f6f4a`, `--ferrugem #b34a26`. Nunca paleta de outro projeto, nunca genérico, nunca paleta da consultoria.

## Referências criativas e stack (A140 a A156)

Antes de codar foram consideradas as referências obrigatórias: Henry Desroches, Ines Cherif, Bruno Arizio, Luis Bizarro, David Heckhoff, ITom, Naresh Khatri, Jay Perry, GSAP ScrollTrigger, Lenis, Three.js, OGL e as skills oil-ui, superdesign-skill, ui-craft e designtaste. Decisões registradas:

| Decisão | Referência | Adotado, adaptado ou rejeitado |
|---|---|---|
| Identidade | Editorial de arquivo e sala de leitura, na linha de Bruno Arizio e Luis Bizarro | Adaptado: trilho vertical com selo e folha pautada, sem copiar obra alguma |
| Layout | Grade editorial numerada, na linha de Henry Desroches | Adaptado: seções 01 a 03, camadas em linhas de livro-caixa |
| Movimento | GSAP ScrollTrigger e Lenis | Rejeitado nesta superfície: demonstração de conferência pede resposta imediata ao clique, movimento é o veredito mudando de estado; movimento reduzido respeitado |
| Tipografia | Serifada editorial do sistema | Adotado: DejaVu Serif e DejaVu Sans do sistema, determinísticas no CI, zero peso de fonte baixada |
| Cena 3D | Three.js e OGL | Rejeitado: não serve a um conferidor de consulta e pesaria no celular |
| Stack | Astro ou Vite contra HTML, CSS e JS puros | HTML puro justificado: uma página de conferência sem estado de servidor, sem build, orçamento medido em `scripts/perf-budget.json`; a alternativa moderna adicionaria peso sem ganho para esta superfície, e o servidor MCP em Python é o produto |

Licenças: nenhuma biblioteca de design externa é embarcada; referências são visuais, sem código, asset ou texto copiado. Anti-referências: cartão genérico de IA recolordido, gradiente roxo de molde, molde do projeto irmão de arquivos, paleta da consultoria fora dela.

## Regras aplicadas

Hierarquia com uma ideia dominante por tela, respiro, contraste WCAG AA, estados aguardando, permitido e bloqueado, carregando e erro com tentar de novo, foco visível, hover, active e desabilitado, toque mínimo de 44px, responsivo na matriz de larguras sem sobreposição, corte ou overflow, alinhamento conferido, movimento reduzido respeitado, degradação sem JavaScript com o conteúdo legível. Screenshots dos viewports olhados e baselines versionadas, gate conjunto de regressão visual, axe e console zero no CI. Descritor de interface e detector de semelhança registrados no log do lote.
