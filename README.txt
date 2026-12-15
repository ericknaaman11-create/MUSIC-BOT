BOT DE MUSICA PARA DISCORD - INSTRUCOES

1. Extraia a pasta music-bot.
2. Instale Python 3.10 ou superior.
3. Instale FFmpeg e adicione a pasta bin ao PATH do Windows.
4. Abra a pasta no VS Code.
5. No terminal, execute:
   pip install -r requirements.txt
6. Renomeie .env.example para .env e preencha as credenciais.
7. No Discord Developer Portal, convide o bot com os escopos:
   bot e applications.commands
   Permissoes: View Channels, Send Messages, Embed Links, Connect e Speak.
8. Execute:
   python main.py

COMANDOS:
 /play <link> - adiciona um link direto de audio/stream autorizado
 /pause - pausa
 /resume - retoma
 /skip - pula
 /stop - para e limpa a fila
 /queue - mostra a fila
 /volume <0-100> - altera volume
 /remove <posicao> - remove item da fila
 /clear - limpa fila
 /leave - desconecta
 /panel - abre painel com botoes
 /spotify <nome> - pesquisa no Spotify
 /spotify_playlist <link> - consulta playlist publica

IMPORTANTE:
- Nunca compartilhe o token do bot. O token que foi exposto anteriormente deve ser
  revogado no Discord Developer Portal e substituido por um novo.
- Spotify API fornece metadados e links, nao o audio para transmitir no Discord.
- /play nesta versao aceita URL direta de audio/stream. Links comuns de paginas
  do YouTube ou Spotify nao sao URLs diretas de audio.
- Use apenas fontes de audio que voce tenha autorizacao para transmitir.
- A fila fica na memoria e e perdida quando o bot reinicia.
