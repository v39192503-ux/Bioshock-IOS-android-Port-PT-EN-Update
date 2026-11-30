# BioShock Port — kit-fonte de correções

Este pacote reúne o código-fonte reutilizável e as instruções para aplicar às versões do BioShock Port as correções que já foram implementadas: localização automática pt-BR/inglês na interface do launcher/port, ícone PNG BioShock, nome e identificação de versão, preservação do comportamento gráfico e validação/assinatura. O ZIP do kit **não contém os APKs finais, keystore nem senhas**.

## O que foi implementado

- **Idioma da interface:** uma classe Smali `LocaleStrings` consulta `Locale.getDefault().getLanguage()`. Se o código do idioma for `pt`, retorna os textos do glossário em português brasileiro; para qualquer outro idioma, retorna a string original em inglês. O glossário completo usado está em `translation.json`.
- **Escopo:** o patch limita-se às strings do launcher e dos menus próprios do port nas classes `LauncherActivity`, `BioShockActivity` e `QuickMenu`. Não traduz nem altera arquivos, textos, áudio, legendas ou bibliotecas do jogo.
- **Valores gráficos protegidos:** as strings internas em minúsculas `fit`, `stretch`, `zoom` e `off` não recebem substituição. Rótulos visíveis como `Off` podem ser traduzidos pelo glossário; isso não muda o valor interno enviado ao motor.
- **Identidade do app:** rótulo do launcher `BioShock`; `versionName` recebe o sufixo `Port (cloud)` (por exemplo, `0.6.5 Port (cloud)`). Package name e versionCode são preservados.
- **Ícone:** o PNG/WebP quadrado original do usuário está em `assets/BioShockiOS.webp`. O recurso final `assets/BioShock-icon-192-zoom.png` é PNG 192×192, com recorte central de 3% em cada borda (ampliação visual aproximada de 6,44%), seguindo a comparação com as capturas de referência. O manifesto aponta `android:icon` e `android:roundIcon` para `@drawable/ic_launcher` em `res/drawable-nodpi/ic_launcher.png`.
- **Tamanho exato:** o usuário autorizou que cada APK permaneça com o tamanho original em bytes. `fit_and_sign.py` calcula esse tamanho pelo APK de origem e, se houver espaço, adiciona bytes zerados em uma entrada de asset reservada e usa comentário ZIP por entrada para o resíduo de até 65.535 bytes. Isso iguala o comprimento do arquivo, mas não é uma restauração byte a byte de cada bloco vazio original. O preenchimento é inerte e assinado. Se o APK recompilado/assinado sem preenchimento já exceder o alvo, o script interrompe: nunca remove conteúdo do jogo para forçar a igualdade.
- **Integridade:** as três variantes foram assinadas novamente com chave local; a assinatura difere da original. Foram verificados tamanho, ZIP, assinatura, alinhamento, metadados e hashes das bibliotecas nativas. Não houve teste de execução em aparelho Android nesta sessão.

## Perfis verificados nesta entrega

Os valores completos e hashes das bibliotecas de origem estão em `profiles/current-variants.json`.

| Variante | Versão mostrada | ABI | Android mínimo | versionCode | Tamanho original/final |
|---|---|---|---:|---:|---:|
| ARM64 v0.6.5 | 0.6.5 Port (cloud) | `arm64-v8a` | API 29 / Android 10 | 605 | 4.429.575 bytes |
| ARM32 Android 8 v0.6.7 | 0.6.7 Port (cloud) | `armeabi-v7a` | API 26 / Android 8 | 607 | 3.016.380 bytes |
| ARM32 v0.6.5 | 0.6.5 Port (cloud) | `armeabi-v7a` | API 29 / Android 10 | 605 | 2.198.711 bytes |

As três compartilham `com.bioshockport.cloud`; portanto, somente uma variante pode ser instalada por vez.

## Arquivos do kit

- `tools/localize_ui.py`: injeta as chamadas para detecção automática de idioma e cria o helper Smali. É idempotente para strings que já tenham a chamada.
- `tools/audit_untranslated.py`: lista strings `const-string` relevantes ainda sem glossário nas classes-alvo.
- `tools/apply_branding.py`: aplica rótulo, sufixo de versão e ícone.
- `tools/fit_and_sign.py`: aplica padding inerte, alinha, assina e verifica o tamanho exato.
- `tools/validate_apk.py`: compara metadados, tamanho e bibliotecas nativas com a fonte; verifica ícone, assinatura e alinhamento.
- `tools/update_apk.py`: orquestra a rotina completa para um APK.
- `translation.json`: glossário pt-BR das strings do launcher/port.
- `profiles/current-variants.json`: package, versionCode, SDK, ABI, nomes finais, tamanhos e hashes conhecidos.
- `assets/`: arte do usuário, PNG final e capturas comparativas.
- `PROMPT_PARA_OUTRA_IA.md`: instrução detalhada para outra IA atualizar APKs correlatos que ainda não tenham as correções.

## Dependências

Ambiente de linha de comando Linux ou macOS com:

- Python 3.10 ou posterior e Pillow (`pip install -r requirements.txt`);
- Java (o trabalho original usou OpenJDK 21);
- Apktool **3.0.3** em arquivo JAR;
- `aapt`, `aapt2`, `zipalign` e `apksigner` acessíveis no `PATH` (Android SDK Build-Tools).

O JAR do Apktool e as ferramentas Android não são redistribuídos neste kit; informe seus caminhos locais. O build anterior usou `/home/ubuntu/work/bioshock_dual/apktool_3.0.3.jar`.

## Assinatura sem segredo no código

Use uma keystore de teste/assinatura que você controla. Não grave senha, keystore ou chave privada no projeto, prompt, Git ou ZIP compartilhado. Exemplo Bash:

```bash
export APK_KEYSTORE_PASS='senha-da-sua-keystore'
export APK_KEY_PASS='senha-da-chave'
```

As variáveis são lidas por `apksigner` com o formato `env:NOME_DA_VARIAVEL`; os valores não ficam no código. O arquivo de keystore deve ser fornecido fora do kit.

## Atualizar um APK

Para cada variante, use o APK original como `--source-apk` e um nome de saída distinto. Exemplo:

```bash
python3 tools/update_apk.py \
  --source-apk /caminho/BioShock-Port-original.apk \
  --output-apk /caminho/saida/BioShock-Port-PT-EN.apk \
  --apktool-jar /caminho/apktool_3.0.3.jar \
  --keystore /caminho/keystore-local.jks \
  --alias ptbr
```

Para conservar o diretório decompilado e os APKs intermediários para inspeção, acrescente `--work-dir /caminho/work-variante`. `update_apk.py` executa: decode → localização → auditoria manual recomendada → identidade/ícone → rebuild → ajuste do tamanho original → alinhamento/assinatura → validação.

Antes de rodar em lote, confira `profiles/current-variants.json` e compare o package, a versão, a ABI, o SDK mínimo e o tamanho de cada fonte. Para novas versões, os dados reais do APK prevalecem sobre qualquer valor de referência antigo.

## Conferência manual recomendada

1. Faça uma cópia dos APKs originais e mantenha-os intactos.
2. Inspecione `aapt dump badging`, `zipinfo` e as bibliotecas `lib/*.so` de cada fonte.
3. Decodifique o APK e confira as classes de interface. Rode `audit_untranslated.py`; acrescente ao glossário somente traduções comprovadas da interface do port.
4. Revise que não foi criado patch em `.so`, assets do jogo, opções gráficas internas ou textos do próprio jogo.
5. Rode `validate_apk.py` com a fonte e a saída. A assinatura da fonte necessariamente muda após recompilação e assinatura local.
6. Instale/teste manualmente em dispositivo de cada API/ABI quando disponível. As verificações automatizadas deste kit são estáticas e não provam funcionamento em hardware.

Na auditoria estática das três fontes desta entrega, `audit_untranslated.py` listou 128, 129 e 128 literais fora do glossário. Esse contador inclui identificadores técnicos, formatos, caminhos, permissões, códigos de idioma, valores internos e símbolos; não equivale ao número de textos visíveis sem tradução. A auditoria serve para triagem e **não comprova por si só 100% de localização visual**. Para alegar cobertura total, revise as telas do launcher/port no aparelho e classifique cada literal pendente antes de ampliar o glossário.

## Avisos para instalação

A assinatura local nova não substitui uma instalação assinada por outra chave. Talvez seja preciso desinstalar a original, o que pode apagar dados locais; faça backup dos salvamentos primeiro. Todos os APKs mantêm o mesmo package name, então instale apenas uma ABI/versão por vez.
