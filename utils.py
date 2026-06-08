import datetime
import logging
import discord

DEFAULT_COLOR = 0x9B59FF
THEME_COLORS = {
    "Economy": 0xF1C40F,
    "Gambling": 0xE74C3C,
    "Pets": 0x2ECC71,
    "Battle": 0xE67E22,
    "Hunt": 0x1ABC9C,
    "Utility": DEFAULT_COLOR,
    "Default": 0x34495E,
}
CATEGORY_EMOJIS = {
    "Economy": "💰",
    "Gambling": "🎲",
    "Pets": "🐾",
    "Battle": "⚔️",
    "Hunt": "🏹",
    "Utility": "✨",
}


def create_progress_bar(current: int, maximum: int, length: int = 12) -> str:
    current = max(0, current)
    maximum = max(1, maximum)
    filled = int((current / maximum) * length)
    empty = length - filled
    bar = "█" * filled + "░" * empty
    return f"{bar} {current:,}/{maximum:,}"


def make_embed(
    title: str,
    description: str | None = None,
    category: str = "Utility",
    color: int | None = None,
    fields: list[tuple[str, str, bool]] | None = None,
    thumbnail: str | None = None,
    footer: str | None = None,
    author: dict | None = None,
) -> discord.Embed:
    embed_color = color or THEME_COLORS.get(category, DEFAULT_COLOR)
    embed = discord.Embed(
        title=title,
        description=description or discord.Embed.Empty,
        color=embed_color,
        timestamp=datetime.datetime.utcnow(),
    )

    if fields:
        for name, value, inline in fields:
            embed.add_field(name=name, value=value, inline=inline)

    footer_text = footer or f"OGO X • {category}"
    embed.set_footer(text=footer_text)

    if thumbnail:
        embed.set_thumbnail(url=thumbnail)

    if author:
        embed.set_author(name=author.get("name", "OGO X"), icon_url=author.get("icon_url"))

    return embed


def success_embed(
    title: str,
    description: str,
    category: str = "Utility",
    fields: list[tuple[str, str, bool]] | None = None,
    thumbnail: str | None = None,
    footer: str | None = None,
) -> discord.Embed:
    return make_embed(
        title=f"✅ {title}",
        description=description,
        category=category,
        fields=fields,
        thumbnail=thumbnail,
        footer=footer,
    )


def error_embed(
    title: str,
    description: str,
    category: str = "Utility",
    thumbnail: str | None = None,
) -> discord.Embed:
    return make_embed(
        title=f"❌ {title}",
        description=description,
        category=category,
        color=0xE74C3C,
        thumbnail=thumbnail,
    )


def economy_embed(
    title: str,
    description: str,
    fields: list[tuple[str, str, bool]] | None = None,
    thumbnail: str | None = None,
    footer: str | None = None,
) -> discord.Embed:
    return make_embed(
        title=f"💰 {title}",
        description=description,
        category="Economy",
        fields=fields,
        thumbnail=thumbnail,
        footer=footer,
    )


def battle_embed(
    title: str,
    description: str,
    fields: list[tuple[str, str, bool]] | None = None,
    thumbnail: str | None = None,
    footer: str | None = None,
) -> discord.Embed:
    return make_embed(
        title=f"⚔️ {title}",
        description=description,
        category="Battle",
        fields=fields,
        thumbnail=thumbnail,
        footer=footer,
    )


def pet_embed(
    title: str,
    description: str,
    fields: list[tuple[str, str, bool]] | None = None,
    thumbnail: str | None = None,
    footer: str | None = None,
) -> discord.Embed:
    return make_embed(
        title=f"🐾 {title}",
        description=description,
        category="Pets",
        fields=fields,
        thumbnail=thumbnail,
        footer=footer,
    )


def format_coins(amount: int) -> str:
    return f"{amount:,} coins"


def parse_amount(amount_str: str, user_balance: int) -> int | None:
    if not amount_str:
        return None
    amount_str = amount_str.strip().lower().replace(",", "")
    if amount_str in ["all", "max"]:
        return user_balance
    if amount_str == "half":
        return user_balance // 2
    if amount_str.endswith("%"):
        try:
            pct = int(amount_str[:-1])
            if 0 < pct <= 100:
                return (user_balance * pct) // 100
        except ValueError:
            pass
    try:
        return int(amount_str)
    except ValueError:
        return None


def to_json(value):
    if value is None:
        return "[]"
    if isinstance(value, (dict, list)):
        return discord.utils.escape_markdown(str(value))
    return str(value)


from discord.ext import commands

async def safe_send(destination, content=None, embed=None, file=None, view=None, mention_author=False, ephemeral=False):
    kwargs = {
        "content": content,
        "embed": embed,
        "file": file,
        "view": view,
    }
    
    # Remove None values
    kwargs = {k: v for k, v in kwargs.items() if v is not None}
    logger = logging.getLogger("ogo_x")
    
    # Check if we should try reply first
    # 1. Try ctx.reply (if destination is a Context and not deleted/invalid)
    if isinstance(destination, commands.Context):
        try:
            return await destination.reply(**kwargs, mention_author=mention_author)
        except Exception as exc:
            logger.warning(f"safe_send reply fallback: {exc}. Trying destination.send.")
            
    # 2. Try send
    # If destination is Interaction
    if isinstance(destination, discord.Interaction):
        try:
            if not destination.response.is_done():
                await destination.response.send_message(**kwargs, ephemeral=ephemeral)
                return await destination.original_response()
            else:
                return await destination.followup.send(**kwargs, ephemeral=ephemeral)
        except Exception as exc:
            logger.warning(f"safe_send interaction fallback: {exc}. Trying channel.send.")
            destination = destination.channel
            
    # Standard messageable send
    if hasattr(destination, "send"):
        try:
            return await destination.send(**kwargs)
        except Exception as exc:
            logger.warning(f"safe_send send fallback: {exc}. Trying plain text fallback.")
            
    # 3. Try plain text fallback
    if embed or view:
        text_content = ""
        if content:
            text_content += f"{content}\n"
        if embed:
            text_content += f"**{embed.title or ''}**\n{embed.description or ''}"
            for field in embed.fields:
                text_content += f"\n**{field.name}**: {field.value}"
        
        fallback_kwargs = {"content": text_content}
        if file:
            fallback_kwargs["file"] = file
            
        if hasattr(destination, "send"):
            try:
                return await destination.send(**fallback_kwargs)
            except Exception as exc:
                logger.error(f"safe_send plain text fallback failed: {exc}")
                
    # 4. Log only (Never crash)
    logger.error("safe_send: All send attempts failed.")
    return None


async def safe_reply(ctx, content=None, embed=None, file=None, view=None, mention_author=False, ephemeral=False):
    return await safe_send(ctx, content=content, embed=embed, file=file, view=view, mention_author=mention_author, ephemeral=ephemeral)


