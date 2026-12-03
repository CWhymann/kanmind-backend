from rest_framework import serializers
from django.contrib.auth import get_user_model
from kanban_app.models import Board, Comment, Task

User = get_user_model()


class UserShortSerializer(serializers.ModelSerializer):
    """Serializer for basic user information."""
    class Meta:
        model = User
        fields = ["id", "email", "fullname"]


class BoardSerializer(serializers.ModelSerializer):
    """Serializer for listing and creating boards."""
    owner_id = serializers.ReadOnlyField(source='owner.id')
    member_count = serializers.SerializerMethodField()
    ticket_count = serializers.SerializerMethodField()
    tasks_to_do_count = serializers.SerializerMethodField()
    tasks_high_prio_count = serializers.SerializerMethodField()
    members = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.all(),
        write_only=True,
        required=False
    )

    class Meta:
        model = Board
        fields = [
            "id",
            "title",
            "member_count",
            "ticket_count",
            "tasks_to_do_count",
            "tasks_high_prio_count",
            "owner_id",
            "members"
        ]

    def get_member_count(self, obj):
        return obj.members.count()

    def get_ticket_count(self, obj):
        return obj.tasks.count()

    def get_tasks_to_do_count(self, obj):
        return obj.tasks.filter(status='to-do').count()

    def get_tasks_high_prio_count(self, obj):
        return obj.tasks.filter(priority='high').count()


class TaskDetailSerializer(serializers.ModelSerializer):
    """Serializer for detailed task information within a board."""
    assignee = UserShortSerializer(source='assigned_to', read_only=True)
    reviewer = UserShortSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "reviewer",
            "due_date",
            "comments_count"
        ]

    def get_comments_count(self, obj):
        return obj.comments.count()


class BoardDetailSerializer(serializers.ModelSerializer):
    """Serializer for retrieving a single board with its members and tasks."""
    owner_id = serializers.ReadOnlyField(source='owner.id')
    members = UserShortSerializer(many=True, read_only=True)
    tasks = TaskDetailSerializer(many=True, read_only=True)

    class Meta:
        model = Board
        fields = ["id", "title", "owner_id", "members", "tasks"]


class BoardUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating board details and members."""
    owner_data = UserShortSerializer(source='owner', read_only=True)
    members_data = UserShortSerializer(source='members', many=True, read_only=True)
    members = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.all(),
        write_only=True,
        required=False
    )

    class Meta:
        model = Board
        fields = ["id", "title", "owner_data", "members_data", "members"]

    def update(self, instance, validated_data):
        members = validated_data.pop('members', None)
        instance = super().update(instance, validated_data)
        if members is not None:
            instance.members.set(members)
        return instance

class BoardIdField(serializers.IntegerField):
    """IntegerField that reads/writes a Board's plain id instead of the Board instance."""
    def to_representation(self, value):
        return value.id if hasattr(value, "id") else value

class TaskSerializer(serializers.ModelSerializer):
    """Serializer for creating and listing tasks."""
    assignee = UserShortSerializer(source='assigned_to', read_only=True)
    reviewer = UserShortSerializer(read_only=True)
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        required=False,
        allow_null=True,
        source="assigned_to"
    )
    reviewer_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        required=False,
        allow_null=True,
        source="reviewer"
    )
    comments_count = serializers.SerializerMethodField()
    board = BoardIdField()

    class Meta:
        model = Task
        fields = [
            "id",
            "board",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "reviewer",
            "assignee_id",
            "reviewer_id",
            "due_date",
            "comments_count"
        ]

    def get_comments_count(self, obj):
        return obj.comments.count()

    def validate(self, attrs):
        board_id = attrs.get("board")
        if not board_id:
            return attrs

        try:
            board = Board.objects.get(id=board_id)
        except Board.DoesNotExist:
            raise serializers.ValidationError({"board": "Board not found."})
        
        assignee = attrs.get("assigned_to")
        if assignee and assignee not in board.members.all() and assignee != board.owner:
            raise serializers.ValidationError({"assignee_id": "Assignee must be a member of the board."})
        
        reviewer = attrs.get("reviewer")
        if reviewer and reviewer not in board.members.all() and reviewer != board.owner:
            raise serializers.ValidationError({"reviewer_id": "Reviewer must be a member of the board."})
        
        return attrs

class TaskUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating a task without allowing board changes."""
    assignee = UserShortSerializer(source='assigned_to', read_only=True)
    reviewer = UserShortSerializer(read_only=True)
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        required=False,
        allow_null=True,
        source="assigned_to"
    )
    reviewer_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        required=False,
        allow_null=True,
        source="reviewer"
    )

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "reviewer",
            "assignee_id",
            "reviewer_id",
            "due_date"
        ]


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for task comments."""
    author = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ["id", "created_at", "author", "content"]

    def get_author(self, obj):
        return obj.author.fullname