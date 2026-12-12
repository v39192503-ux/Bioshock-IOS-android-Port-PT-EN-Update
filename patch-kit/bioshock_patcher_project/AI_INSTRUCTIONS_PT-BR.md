# Patcher adaptável — BioShock Port PT-BR

## Objetivo
O patcher mantém um glossário cumulativo e aplica traduções seguras nas duas arquiteturas do launcher BioShock Port. O fluxo não deve ficar preso a um SHA-256 ou versionName específico: cada atualização é identificada pelos próprios APKs, desde que o pacote e as estruturas sejam compatíveis.

## O que é automático
1. Recebe exatamente dois APKs originais.
2. Analisa package, versionName, assinatura, DEX, ABIs e bibliotecas nativas.
3. Confirma que os arquivos pertencem à mesma versão e são ARM32 + ARM64.
4. Descobre strings ainda não traduzidas no DEX do launcher, resources.arsc e XMLs binários de res.
5. Reutiliza todo o glossário cumulativo.
6. Exporta strings seguras novas em um modelo JSON para tradução manual gratuita; não chama API externa.
7. Valida placeholders, quebras de linha, espaços, aspas e parênteses.
8. Aplica a tradução nos dois APKs e executa testes, assinatura e comparação das bibliotecas.
9. Atualiza o glossário versionado e o CHANGELOG_PT-BR.md.
10. Publica APKs, relatórios e source público juntos.

## Tradução gratuita de novas strings
Não configurar BIOSHOCK_TRANSLATION_API_KEY nem qualquer chave de tradução. Quando houver textos seguros novos, o workflow cria um artefato com um JSON-modelo e interrompe a publicação. Baixe o artefato, traduza/revise os valores mantendo as chaves originais e todos os placeholders, copie o JSON preenchido para data/, registre seu caminho em data/config.json -> translation_files, faça commit e execute novamente o workflow com uma nova tag de saída.

A tradução pode ser feita com revisão humana/assistida, sem API paga. O workflow não publica se houver qualquer texto seguro pendente ou estrutura de recurso não auditada.

## Segurança e cobertura
- Entradas marcadas como risky ou ligadas à lógica não são traduzidas automaticamente.
- Os pares de tradução precisam preservar placeholders, novas linhas, espaços de borda, aspas e parênteses.
- O workflow exige zero strings seguras pendentes antes de assinar/publicar.
- Strings protegidas permanecem intactas e são listadas no relatório para revisão.
- DEX desconhecido, XML não suportado, package inesperado, ABI ausente, versões divergentes ou falha de assinatura interrompem o processo.
- "Universal" significa adaptável às novas versões do mesmo BioShock Port e às estruturas suportadas; não significa patch binário garantido para qualquer app ou qualquer formato futuro.

## Assinatura
O certificado estável do projeto deve continuar com SHA-256:
aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50

O workflow precisa do secret BIOSHOCK_SIGNING_KEY_B64 com a chave privada original. Nunca gerar outra chave numa atualização normal. Nunca publicar a chave privada.

## Execução
GitHub Actions → BioShock PT-BR universal update → Run workflow.
Informar a tag temporária com os dois APKs originais e uma tag nova para a Release final.

A publicação só é concluída depois que ARM32 e ARM64 passam pelos testes e aparecem juntos na Release.
