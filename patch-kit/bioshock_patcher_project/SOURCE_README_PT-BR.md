# BioShock Port — Source do patch PT-BR universal

Este source contém o patcher do launcher do BioShock Port e os glossários cumulativos em português brasileiro. Ele foi preparado para receber futuras versões do mesmo port e processar as variantes ARM32 e ARM64 juntas.

## O que o patcher traduz
- Strings de interface no DEX das classes do launcher.
- Strings seguras em resources.arsc.
- Strings seguras em XMLs binários compatíveis dentro de res/.

O patcher não deve modificar comandos, identificadores, nomes de arquivos, intents, permissões, configurações, logs técnicos, métodos DEX ou bibliotecas nativas. Textos ligados à lógica e candidatos marcados como risky permanecem intactos.

## Atualização automática pelo GitHub Actions
Use **Actions → BioShock PT-BR universal update → Run workflow**. Informe:
- Tag de uma Release temporária com exatamente os dois APKs originais da mesma versão.
- Uma tag nova para a Release PT-BR.

O workflow identifica package, versionName, versionCode, ARM32/ARM64 e bibliotecas diretamente nos APKs. Não existe mais uma trava por SHA-256/versionName antigo. Estruturas DEX/AXML desconhecidas, recursos não suportados ou qualquer falha de segurança interrompem a publicação.

## Tradução de textos novos
Quando aparecem strings novas e seguras, o workflow usa um endpoint OpenAI-compatible. Configure em GitHub Settings → Secrets and variables → Actions:
- Secret BIOSHOCK_TRANSLATION_API_KEY.
- Opcional: variables BIOSHOCK_TRANSLATION_API_URL e BIOSHOCK_TRANSLATION_MODEL.

A API pode gerar cobrança conforme o provedor/modelo. Sem a chave, uma versão sem novas strings seguras ainda pode ser processada; se surgirem strings seguras novas, a Release não será publicada parcialmente.

O glossário novo é salvo em JSON versionado e registrado em data/config.json. Placeholders, ordem dos placeholders, quebras de linha, espaços nas pontas, aspas e parênteses são validados antes de aceitar a tradução.

## Assinatura e dados privados
O certificado estável do projeto tem SHA-256:

```text
aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50
```

Para manter atualização por cima, o GitHub Actions precisa do secret BIOSHOCK_SIGNING_KEY_B64 com a chave privada original. A chave privada não faz parte deste source público e nunca deve ser enviada ao GitHub, ao ZIP público ou ao APK. Nunca gerar uma chave nova numa atualização normal.

## Verificações
Antes de publicar, o workflow:
- Exige o par ARM32 + ARM64 da mesma versão.
- Exige zero strings seguras pendentes.
- Executa self-tests independentes nas duas variantes.
- Verifica assinatura v2 com o certificado estável.
- Confirma que as bibliotecas nativas permanecem idênticas.
- Gera inventários, relatórios, hashes e changelog.

O teste automatizado não substitui a instalação e execução em um aparelho Android. A Release deve informar honestamente se o teste em aparelho foi realizado.
