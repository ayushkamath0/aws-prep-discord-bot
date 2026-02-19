import discord
import random
import os
from discord.ext import commands

intents = discord.Intents.default()
client = commands.Bot(command_prefix='!', intents=intents)

# I kept the token variable as an environment variable for security reasons
my_secret = os.environ['TOKEN']

aws_questions = [
    {
        "question": "What is AWS?",
        "choices": ["A. A cloud service provider", "B. A programming language", 
                    "C. An operating system"],
        "answer": "A"
    },
    {
        "question": "What does EC2 stand for?",
        "choices": ["A. Elastic Cloud Compute", "B. Elastic Compute Cloud", 
                    "C. Elastic Cloud Connection"],
        "answer": "B"
    },
    {
        "question": "Which service provides monitoring for cloud resources + apps?",
        "choices": ["A. AWS CloudTrail", "B. AWS Config", "C. Amazon CloudWatch"],
        "answer": "C"
    },
    {
        "question": "What does AWS CloudTrail provide?",
        "choices": ["A. Logs of API calls made on your account",
                    "B. Performance metrics of AWS services", 
                    "C. Configuration history of your AWS resources"],
        "answer": "A"
    },
    {
        "question": "Which AWS service helps track changes to AWS resources?",
        "choices": ["A. AWS Config", "B. Amazon CloudWatch", "C. AWS CloudTrail"],
        "answer": "A"
    },
    {
        "question": "What is Amazon CloudFront?",
        "choices": ["A. A content delivery network service", "B. A data warehousing service", 
                    "C. A relational database service"],
        "answer": "A"
    },
    {
        "question": "What is Amazon Aurora?",
        "choices": ["A. A fully managed MySQL and PostgreSQL-compatible database service", 
                    "B. A cloud storage service", "C. A machine learning service"],
        "answer": "A"
    },
    {
        "question": "What does Amazon Athena allow you to do?",
        "choices": ["A. Perform interactive queries on data in S3 using standard SQL", 
                    "B. Monitor AWS resources", "C. Manage containerized applications"],
        "answer": "A"
    },
    {
        "question": "Which of the following is NOT a type of IAM identity?",
        "choices": ["A. IAM User", "B. IAM Policy", "C. IAM Role"],
        "answer": "B"
    },
    {
        "question": "What is an IAM User?",
        "choices": ["A. An entity that represents a person or application", 
                    "B. A policy document",
                    "C. A service that provides cloud storage"],
        "answer": "A"
    },
    {
        "question": "What is the purpose of an IAM Role?",
        "choices": ["A. To assign permissions to AWS resources", 
                    "B. To provide temporary access to AWS resources",
                    "C. To create a new IAM user"],
        "answer": "B"
    },
    {
        "question": "Which IAM entity is used to group multiple users and attach policies to them?",
        "choices": ["A. IAM Role", "B. IAM Policy", "C. IAM Group"],
        "answer": "C"
    },
    {
        "question": "What is Amazon Redshift?",
        "choices": ["A. A data warehousing service", "B. A cloud storage service", 
                    "C. A serverless compute service"],
        "answer": "A"
    },
    {
        "question": "What is the primary use of Amazon Route 53?",
        "choices": ["A. Domain Name System (DNS) web service", "B. Content Delivery Network (CDN)", 
                    "C. Data warehousing"],
        "answer": "A"
    },
    {
        "question": "Which is a Disaster Recovery deployment mechanism?",
        "choices": ["A. Multi-AZ Deployment", "B. Elastic Load Balancing",
                    "C. Auto Scaling"],
        "answer": "A"
    },
    {
        "question": "What does Amazon RDS provide?",
        "choices": ["A. A relational database service",
                    "B. A content delivery network", 
                    "C. An object storage service"],
        "answer": "A"
    },
    {
        "question":"Which support plan provides Technical Account Manager access?",
        "choices": ["A. Basic Support", "B. Developer Support",
                    "C. Enterprise Support"],
        "answer": "C"
    },
    {
        "question":"Which AWS support plan offers 24/7 access to customer service?",
        "choices": ["A. Basic Support", "B. Developer Support",
                    "C. Business Support"],
        "answer": "A"
    },
    {
        "question": "What's the difference between CloudWatch and CloudTrail?",
        "choices":["A.CloudWatch monitors resources+apps;CloudTrail logs API calls",
                    "B.CloudWatch data warehousing;CloudTrail content delivery",
                    "C. CloudWatch -> IAM users; CloudTrail ->IAM policies"],
        "answer": "A"
    },
    {
        "question":"Which service lets you audit+monitor changes to AWS resources?",
        "choices": ["A. AWS CloudTrail", "B. AWS Config", "C. Amazon CloudFront"],
        "answer": "B"
    },
    {
        "question": "What does AWS Config provide?",
        "choices":["A.Configuration history + change notifs for AWS resources", 
                    "B.Monitoring of cloud resources", "C. Logging of API calls"],
        "answer": "A"
    },
    {
        "question":"Which IAM entity would u use to enforce perms for a user group",
        "choices": ["A. IAM Role", "B. IAM Policy", "C. IAM Group"],
        "answer": "C"
    },
    {
        "question": "How does Amazon Athena charge for queries?",
        "choices": ["A. Per query", "B. By the hour",
                    "C.By the amount of data scanned"],
        "answer": "C"
    },
    # ... add more questions here
]

@client.event
async def on_ready():
    print(f'Logged in as {client.user}')

@client.command(name='quiz')
async def start_quiz(ctx):
    await quiz(ctx.channel, ctx.author)

class QuizButton(discord.ui.Button):
    def __init__(self, label, correct_answer, *args, **kwargs):
        super().__init__(label=label, *args, **kwargs)
        self.correct_answer = correct_answer

    async def callback(self, interaction: discord.Interaction):
        if self.label.startswith(self.correct_answer):
            await interaction.response.send_message('✅ Correct! Here is your next question:', ephemeral=True)
            interaction.client.data["score"] += 1
        else:
            await interaction.response.send_message(f'❌ Wrong! The correct answer was {self.correct_answer}.', ephemeral=True)
            await interaction.message.edit(content=f'Your final score is {interaction.client.data["score"]} out of 5.', view=None)
            return

        await send_next_question(interaction.message.channel, interaction.client.data["author"])

class QuizView(discord.ui.View):
    def __init__(self, correct_answer, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.correct_answer = correct_answer

async def send_next_question(channel, author):
    if "questions_asked" not in client.data:
        client.data["questions_asked"] = 0
    if client.data["questions_asked"] >= 5:
        await channel.send(f'Your final score is {client.data["score"]} out of 5.')
        return

    question = random.choice(aws_questions)
    choices = question["choices"]
    random.shuffle(choices)
    correct_answer = next(choice for choice in choices if choice.startswith(question["answer"]))

    embed = discord.Embed(title="AWS Quiz", description=question["question"], color=0xFF9900)
    embed.add_field(name="Choices", value="\n".join(choices), inline=False)

    view = QuizView(correct_answer)
    for choice in choices:
        view.add_item(QuizButton(label=choice, correct_answer=question["answer"], style=discord.ButtonStyle.primary))

    client.data["questions_asked"] += 1
    await channel.send(embed=embed, view=view)

async def quiz(channel, author):
    client.data = {
        "score": 0,
        "questions_asked": 0,
        "author": author
    }
    await send_next_question(channel, author)

@client.command(name='help_quiz')
async def help_quiz(ctx):
    embed = discord.Embed(title="Quiz Help", description="Commands:", color=0x00ff00)
    embed.add_field(name="!quiz", value="Start the AWS quiz.", inline=False)
    embed.add_field(name="!help_quiz", value="Show this help message.", inline=False)
    await ctx.send(embed=embed)

@client.command(name='quit_quiz')
async def quit_quiz(ctx):
    await ctx.send('You have exited the quiz.')

client.run(my_secret)
