"""
Team and Team Member database models for collaboration
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey, Boolean
from database_types import JSONBCompat, ARRAYCompat, INETCompat
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class TeamRole(str, enum.Enum):
    """Team member role enumeration"""
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


class TeamStatus(str, enum.Enum):
    """Team status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class MemberStatus(str, enum.Enum):
    """Team member status enumeration"""
    ACTIVE = "active"
    INVITED = "invited"
    INACTIVE = "inactive"
    REMOVED = "removed"


class Team(Base):
    """
    Team model for collaboration
    """
    __tablename__ = "teams"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Team Identifier
    team_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Basic Information
    name = Column(String(200), nullable=False)
    description = Column(Text)
    
    # Status
    status = Column(Enum(TeamStatus), default=TeamStatus.ACTIVE, nullable=False, index=True)
    
    # Settings
    settings = Column(JSONBCompat)  # Team-specific settings
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String(100))
    updated_by = Column(String(100))
    
    # Relationships
    # members = relationship("TeamMember", back_populates="team")
    
    def __repr__(self):
        return f"<Team(id={self.id}, name='{self.name}')>"


class TeamMember(Base):
    """
    Team Member model for team membership
    """
    __tablename__ = "team_members"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign Keys
    team_id = Column(Integer, ForeignKey('teams.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Role and Permissions
    role = Column(Enum(TeamRole), nullable=False, default=TeamRole.MEMBER)
    permissions = Column(JSONBCompat)  # Custom permissions
    
    # Status
    status = Column(Enum(MemberStatus), default=MemberStatus.ACTIVE, nullable=False, index=True)
    
    # Invitation Details
    invited_by = Column(String(100))
    invited_at = Column(DateTime)
    invitation_accepted_at = Column(DateTime)
    
    # Activity
    last_active_at = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Unique constraint on team_id and user_id combination
    # __table_args__ = (UniqueConstraint('team_id', 'user_id', name='uq_team_user'),)
    
    # Relationships
    # team = relationship("Team", back_populates="members")
    # user = relationship("User", back_populates="team_memberships")
    
    def __repr__(self):
        return f"<TeamMember(id={self.id}, team_id={self.team_id}, user_id={self.user_id}, role='{self.role}')>"
