# PC2Android v0.1 — GitHub Actions

Este repositório compila a interface PC2Android em um executável Windows usando GitHub Actions.

## Como gerar o EXE pelo GitHub

1. Crie um repositório no GitHub.
2. Envie todos os arquivos e pastas deste projeto para a raiz do repositório.
3. Abra a aba **Actions**.
4. Selecione **Build PC2Android for Windows**.
5. Clique em **Run workflow** (ou faça um push na branch `main`/`master`).
6. Quando terminar, abra a execução concluída e baixe o artefato **PC2Android-Windows**.
7. Extraia o ZIP do artefato: dentro estará `PC2Android.exe`.

## O que a versão 0.1 faz
- Seleciona a pasta de um jogo ou um executável `.exe`.
- Examina os arquivos e procura indícios de engines.
- Mostra e exporta um relatório técnico JSON.

## Limitação importante
O EXE gerado pelo workflow é o próprio programa PC2Android, não um conversor universal de jogos. Um executável Windows não pode ser simplesmente recompilado em APK. Portar um jogo normalmente exige código-fonte e recompilação para Android, ou uma solução específica de compatibilidade/emulação. A análise de engine é apenas uma estimativa.

O programa não baixa jogos nem remove DRM. Use arquivos de jogos que você tem direito de utilizar.
