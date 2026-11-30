# Prompt de execução para outra IA — atualizar APKs BioShock Port

Copie este texto para a IA que fará a atualização e forneça os APKs originais que ainda não têm as correções. Inclua também a pasta deste kit-fonte.

---

## Tarefa

Atualize cada APK original do **BioShock Port** que ainda não contenha as correções documentadas neste kit. Entregue APKs separados por ABI/versão e um relatório de validação. Use os scripts existentes em `tools/` e o glossário `translation.json`; não refaça o patch por um método incompatível sem explicar por quê.

## Resultado esperado

1. Interface do launcher e menus próprios do port em pt-BR quando o idioma do Android for português; para qualquer outro idioma, inglês original.
2. Rótulo do aplicativo `BioShock`.
3. `versionName` no formato `<versão original> Port (cloud)`, por exemplo, `0.6.5 Port (cloud)` ou `0.6.7 Port (cloud)`.
4. Ícone PNG BioShock em todas as variantes: use `assets/BioShockiOS.webp` como fonte, aplique recorte central de 3% em cada borda e gere PNG quadrado de 192×192 px. O fator de ampliação visual é cerca de 1,0644×, escolhido para aproximar a área visível do ícone da referência Ninja Gaiden Black. Aponte `android:icon` e `android:roundIcon` para `@drawable/ic_launcher`, localizado em `res/drawable-nodpi/ic_launcher.png`.
5. Mantenha exatamente o tamanho em bytes de cada APK original, se o APK reconstruído/assinado couber no alvo. O usuário autorizou padding **inerte** com bytes zerados e comentário ZIP por entrada para completar o tamanho. Não apague nenhum dado funcional para caber.
6. Preserve package name, versionCode, minSdk, targetSdk, ABI, ícone de quaisquer telas não relacionadas, comportamento do launcher e bibliotecas nativas originais. Para os três perfis já examinados, os dados estão em `profiles/current-variants.json`.

## Restrições obrigatórias

- O escopo de tradução é exclusivamente a UI do launcher/port (em especial `LauncherActivity`, `BioShockActivity` e `QuickMenu`). Não traduza nem modifique os textos, áudio, legendas, assets, dados ou executáveis do jogo BioShock.
- Use `Locale.getDefault().getLanguage()`. O código `pt` cobre português brasileiro e outras variantes portuguesas; não adicione lógica de região que deixe usuários em português sem tradução. Qualquer idioma que não seja `pt` deve receber o texto inglês original.
- Não traduza nem altere os valores internos gráficos em minúsculas `fit`, `stretch`, `zoom` e `off`. Rótulos visíveis como `Off` podem ser localizados quando estiverem no glossário; diferencie rótulo de valor interno.
- Não altere `lib/*.so`, parâmetros do motor gráfico, package name, versionCode, SDK mínimo/alvo, permissões ou ABI para “modernizar” o APK. A assinatura nova é necessária após recompilação, mas documente que ela não corresponde à original.
- Nunca inclua a senha/keystore no código, prompt, ZIP, README ou log. Use `APK_KEYSTORE_PASS` e `APK_KEY_PASS` como variáveis de ambiente e uma keystore local do usuário.
- Não alegue teste em aparelho se houve somente validação estática.

## Procedimento por APK

1. **Identifique e registre a fonte.** Confirme que cada arquivo é um APK/ZIP íntegro; registre tamanho exato, package, versionCode/versionName, minSdk, targetSdk, ABI(s), ícone existente e hashes SHA-256 de todas as bibliotecas `lib/*.so`. Não use apenas o nome do arquivo para inferir arquitetura.
2. **Decodifique uma cópia.** Use Apktool 3.0.3, preserve o original e verifique quais classes Smali implementam launcher, quick menu e atividade do jogo/port. As três versões anteriormente analisadas usam `smali_classes3/com/bioshockport/` e as classes-alvo definidas no patcher.
3. **Faça auditoria de strings.** Rode `tools/audit_untranslated.py <decoded_dir> translation.json`. Compare cada string não mapeada com a UI real; traduza somente strings visíveis e comprovadas do launcher/port. Não invente traduções nem altere texto de jogo ou tokens técnicos.
4. **Aplique localização.** Rode `tools/localize_ui.py <decoded_dir> translation.json`. Inspecione o helper gerado `LocaleStrings.smali`; confirme que `pt` retorna glossário pt-BR e que o fallback devolve a string inglesa intacta. Confirme que `fit`, `stretch`, `zoom`, `off` não receberam chamada de tradução.
5. **Aplique identidade visual.** Rode `tools/apply_branding.py <decoded_dir> assets/BioShockiOS.webp`. Confirme no manifesto que o rótulo é `BioShock`, que o ícone principal e `roundIcon` apontam para `@drawable/ic_launcher`, e que `versionName` inclui `Port (cloud)` uma única vez. Confira o PNG gerado e os recursos no pacote compilado.
6. **Reconstrua limpo.** Use Apktool 3.0.3 e `aapt2`. Remova artefatos de build antigos no diretório decodificado antes de reconstruir para evitar que recursos excluídos permaneçam no APK. Não omita classes DEX ou bibliotecas.
7. **Iguale o tamanho original.** Passe o tamanho em bytes medido na fonte para `tools/fit_and_sign.py` (ou use `tools/update_apk.py`, que automatiza a etapa). O script pode acrescentar bytes zerados em `assets/.size-preservation.bin` e, quando necessário, bytes no comentário ZIP de uma entrada (limite ZIP de 65.535 bytes). Esses bytes são inertes e assinados. Se o APK sem padding já for maior que a fonte, **pare e informe a incompatibilidade**; não remova dados do jogo, bibliotecas, strings importantes ou recursos usados para forçar o tamanho. Em tal situação, solicite autorização para uma alternativa ou proponha redução segura de recursos não funcionais.
8. **Assine e verifique.** Use `zipalign -f 4` antes de `apksigner sign`, uma keystore local e as variáveis `APK_KEYSTORE_PASS`/`APK_KEY_PASS`. Rode `apksigner verify --verbose`, `zipalign -c 4` e `ZipFile.testzip()`.
9. **Compare fonte e final.** Rode `tools/validate_apk.py --original <fonte> --patched <final>`. Exija tamanho idêntico, package/versionCode/minSdk/targetSdk/ABI idênticos, versionName com sufixo esperado, rótulo e PNG presentes, hashes nativos idênticos, assinatura/alinhamento válidos e helper de idioma nos DEX.
10. **Relate limites.** Informe qualquer string relevante ainda não localizada e se a instalação/execução foi ou não testada em aparelho. APKs com o mesmo package não podem ser instalados simultaneamente. Avise que a assinatura local difere da original e que pode ser necessário desinstalar a versão anterior; recomende backup dos salvamentos.

## Perfis de referência já conhecidos

- v0.6.5 ARM64: package `com.bioshockport.cloud`, versionCode `605`, minSdk `29`, targetSdk `34`, ABI `arm64-v8a`, tamanho-fonte `4.429.575` bytes.
- v0.6.7 ARM32 compatível com Android 8: versionCode `607`, minSdk `26`, targetSdk `34`, ABI `armeabi-v7a`, tamanho-fonte `3.016.380` bytes.
- v0.6.5 ARM32: versionCode `605`, minSdk `29`, targetSdk `34`, ABI `armeabi-v7a`, tamanho-fonte `2.198.711` bytes.

Esses alvos servem somente às fontes correspondentes. Para outra atualização, use o tamanho e metadados medidos no novo APK original, nunca presuma que os bytes são iguais aos da tabela.

## Saídas solicitadas

Para cada variante: APK final com nome que indique versão, API mínima e ABI; relatório curto de validação com o tamanho exato, versionName, minSdk, ABI, hashes nativos e status de assinatura/alinhamento; e um leia-me de instalação. Não inclua keystore nem senhas no pacote de entrega.

---
