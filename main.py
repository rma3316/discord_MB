import discord
from discord.ext import commands
import re
import datetime
import os
from dotenv import load_dotenv

# .env 파일에서 환경 변수 불러오기
load_dotenv()

# 봇의 인텐트 설정 (메시지 내용을 읽기 위해 message_content 인텐트가 필요합니다)
intents = discord.Intents.default()
intents.message_content = True

# 봇 생성
bot = commands.Bot(command_prefix="!", intents=intents)

# 디스코드 초대 링크를 찾는 정규 표현식
INVITE_REGEX = re.compile(r"(https?://)?(www\.)?(discord\.(gg|io|me|li|com/invite)/[a-zA-Z0-9]+)", re.IGNORECASE)

@bot.event
async def on_ready():
    print(f'봇이 준비되었습니다: {bot.user} (ID: {bot.user.id})')
    print('------')

@bot.event
async def on_message(message):
    # 봇 자신의 메시지는 무시
    if message.author == bot.user:
        return
    
    # 관리자는 예외 처리
    if message.author.guild_permissions.administrator:
        await bot.process_commands(message)
        return

    # 메시지 내용에 초대 링크가 포함되어 있는지 확인
    if INVITE_REGEX.search(message.content):
        try:
            # 메시지 삭제
            await message.delete()
            
            # 5분(300초) 타임아웃 설정
            duration = datetime.timedelta(minutes=5)
            await message.author.timeout(duration, reason="디스코드 초대 링크 게시")
            
            # 경고 메시지 전송 (10초 후 자동 삭제)
            warning_msg = await message.channel.send(f"{message.author.mention}, 디스코드 초대 링크를 보낼 수 없습니다. 5분간 채팅이 금지됩니다.")
            await warning_msg.delete(delay=10.0)
            
            print(f"[{datetime.datetime.now()}] {message.author}님이 초대 링크를 올려 타임아웃 되었습니다.")
            
        except discord.Forbidden:
            print("권한 오류: 메시지를 삭제하거나 유저를 타임아웃할 권한이 봇에게 없습니다.")
        except discord.HTTPException as e:
            print(f"오류 발생: {e}")

    # 다른 명령어들도 정상적으로 처리되도록 추가
    await bot.process_commands(message)

if __name__ == '__main__':
    # .env 파일에 저장된 토큰을 가져와서 봇 실행
    token = os.getenv('DISCORD_BOT_TOKEN')
    if not token:
        print("에러: .env 파일에 DISCORD_BOT_TOKEN이 설정되지 않았습니다.")
    else:
        bot.run(token)
