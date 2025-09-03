"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-20 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create templates table without enum types first
    op.create_table('templates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('type', sa.String(length=20), nullable=False, server_default='campaign'),
        sa.Column('subject', sa.Text(), nullable=False, server_default=''),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('is_default', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_templates_name', 'templates', ['name'])
    op.create_index('idx_templates_type', 'templates', ['type'])

    # Create lists table
    op.create_table('lists',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('uuid', postgresql.UUID(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('type', sa.String(length=20), nullable=False, server_default='public'),
        sa.Column('optin', sa.String(length=20), nullable=False, server_default='single'),
        sa.Column('tags', sa.ARRAY(sa.Text()), nullable=False, server_default='{}'),
        sa.Column('description', sa.Text(), nullable=False, server_default=''),
        sa.Column('subscriber_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('uuid'),
        sa.UniqueConstraint('name')
    )
    op.create_index('idx_lists_uuid', 'lists', ['uuid'])
    op.create_index('idx_lists_type', 'lists', ['type'])

    # Create subscribers table
    op.create_table('subscribers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('uuid', postgresql.UUID(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('email', sa.String(length=200), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False, server_default=''),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='enabled'),
        sa.Column('attribs', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('uuid'),
        sa.UniqueConstraint('email')
    )
    op.create_index('idx_subscribers_uuid', 'subscribers', ['uuid'])
    op.create_index('idx_subscribers_email', 'subscribers', ['email'])
    op.create_index('idx_subscribers_status', 'subscribers', ['status'])

    # Create campaigns table
    op.create_table('campaigns',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('uuid', postgresql.UUID(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('subject', sa.Text(), nullable=False),
        sa.Column('from_email', sa.String(length=200), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('altbody', sa.Text()),
        sa.Column('content_type', sa.String(length=20), nullable=False, server_default='richtext'),
        sa.Column('send_at', sa.DateTime(timezone=True)),
        sa.Column('headers', postgresql.JSONB(), nullable=False, server_default='[]'),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='draft'),
        sa.Column('tags', sa.ARRAY(sa.Text()), nullable=False, server_default='{}'),
        sa.Column('type', sa.String(length=20), nullable=False, server_default='regular'),
        sa.Column('messenger', sa.String(length=200), nullable=False, server_default='email'),
        sa.Column('template_id', sa.Integer(), sa.ForeignKey('templates.id'), nullable=True),
        sa.Column('to_send', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('sent', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('max_subscriber_id', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('last_subscriber_id', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('archive', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('archive_slug', sa.String(length=200)),
        sa.Column('archive_template_id', sa.Integer(), sa.ForeignKey('templates.id'), nullable=True),
        sa.Column('archive_meta', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.Column('started_at', sa.DateTime(timezone=True)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('uuid'),
        sa.UniqueConstraint('name')
    )
    op.create_index('idx_campaigns_uuid', 'campaigns', ['uuid'])
    op.create_index('idx_campaigns_status', 'campaigns', ['status'])
    op.create_index('idx_campaigns_type', 'campaigns', ['type'])
    op.create_index('idx_campaigns_template_id', 'campaigns', ['template_id'])

    # Create subscriber_lists association table
    op.create_table('subscriber_lists',
        sa.Column('subscriber_id', sa.Integer(), sa.ForeignKey('subscribers.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('list_id', sa.Integer(), sa.ForeignKey('lists.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='unconfirmed'),
        sa.Column('optin_ip', sa.String(length=45)),
        sa.Column('optout_ip', sa.String(length=45)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('subscriber_id', 'list_id')
    )
    op.create_index('idx_sub_lists_sub_id', 'subscriber_lists', ['subscriber_id'])
    op.create_index('idx_sub_lists_list_id', 'subscriber_lists', ['list_id'])
    op.create_index('idx_sub_lists_status', 'subscriber_lists', ['status'])

    # Create campaign_lists association table
    op.create_table('campaign_lists',
        sa.Column('campaign_id', sa.Integer(), sa.ForeignKey('campaigns.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('list_id', sa.Integer(), sa.ForeignKey('lists.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.PrimaryKeyConstraint('campaign_id', 'list_id')
    )
    op.create_index('idx_camp_lists_camp_id', 'campaign_lists', ['campaign_id'])
    op.create_index('idx_camp_lists_list_id', 'campaign_lists', ['list_id'])

    # Create campaign_views table
    op.create_table('campaign_views',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('campaign_id', sa.Integer(), sa.ForeignKey('campaigns.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('subscriber_id', sa.Integer(), sa.ForeignKey('subscribers.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_views_camp_id', 'campaign_views', ['campaign_id'])
    op.create_index('idx_views_sub_id', 'campaign_views', ['subscriber_id'])
    op.create_index('idx_views_date', 'campaign_views', [sa.text("(TIMEZONE('UTC', created_at)::DATE)")])

    # Create media table
    op.create_table('media',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('uuid', postgresql.UUID(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('filename', sa.String(length=200), nullable=False),
        sa.Column('thumb', sa.String(length=200), nullable=False, server_default=''),
        sa.Column('provider', sa.String(length=200), nullable=False, server_default='filesystem'),
        sa.Column('meta', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('uuid')
    )
    op.create_index('idx_media_uuid', 'media', ['uuid'])

    # Create campaign_media association table
    op.create_table('campaign_media',
        sa.Column('campaign_id', sa.Integer(), sa.ForeignKey('campaigns.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('media_id', sa.Integer(), sa.ForeignKey('media.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.PrimaryKeyConstraint('campaign_id', 'media_id')
    )

    # Create links table
    op.create_table('links',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('uuid', postgresql.UUID(), nullable=False, server_default=sa.text('gen_random_uuid()')),
        sa.Column('url', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('uuid'),
        sa.UniqueConstraint('url')
    )
    op.create_index('idx_links_uuid', 'links', ['uuid'])

    # Create link_clicks table
    op.create_table('link_clicks',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('campaign_id', sa.Integer(), sa.ForeignKey('campaigns.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('subscriber_id', sa.Integer(), sa.ForeignKey('subscribers.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('link_id', sa.Integer(), sa.ForeignKey('links.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_clicks_camp_id', 'link_clicks', ['campaign_id'])
    op.create_index('idx_clicks_sub_id', 'link_clicks', ['subscriber_id'])
    op.create_index('idx_clicks_link_id', 'link_clicks', ['link_id'])
    op.create_index('idx_clicks_date', 'link_clicks', [sa.text("(TIMEZONE('UTC', created_at)::DATE)")])

    # Create settings table
    op.create_table('settings',
        sa.Column('key', sa.String(length=200), nullable=False),
        sa.Column('value', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.PrimaryKeyConstraint('key')
    )

    # Create bounces table
    op.create_table('bounces',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('subscriber_id', sa.Integer(), sa.ForeignKey('subscribers.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False),
        sa.Column('campaign_id', sa.Integer(), sa.ForeignKey('campaigns.id', ondelete='SET NULL', onupdate='CASCADE'), nullable=True),
        sa.Column('type', sa.String(length=20), nullable=False, server_default='hard'),
        sa.Column('source', sa.Text(), nullable=False, server_default=''),
        sa.Column('meta', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_bounces_sub_id', 'bounces', ['subscriber_id'])
    op.create_index('idx_bounces_camp_id', 'bounces', ['campaign_id'])
    op.create_index('idx_bounces_source', 'bounces', ['source'])
    op.create_index('idx_bounces_date', 'bounces', [sa.text("(TIMEZONE('UTC', created_at)::DATE)")])

    # Create roles table
    op.create_table('roles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('type', sa.String(length=20), nullable=False, server_default='user'),
        sa.Column('parent_id', sa.Integer(), sa.ForeignKey('roles.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=True),
        sa.Column('list_id', sa.Integer(), sa.ForeignKey('lists.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=True),
        sa.Column('permissions', sa.ARRAY(sa.Text()), nullable=False, server_default='{}'),
        sa.Column('name', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_roles', 'roles', ['parent_id', 'list_id'], unique=True)
    op.create_index('idx_roles_name', 'roles', ['type', 'name'], unique=True, postgresql_where=sa.text('name IS NOT NULL'))

    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.Text(), nullable=False),
        sa.Column('password_login', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('password', sa.Text(), nullable=True),
        sa.Column('email', sa.Text(), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('avatar', sa.Text(), nullable=True),
        sa.Column('type', sa.String(length=20), nullable=False, server_default='user'),
        sa.Column('user_role_id', sa.Integer(), sa.ForeignKey('roles.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('list_role_id', sa.Integer(), sa.ForeignKey('roles.id', ondelete='CASCADE'), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='disabled'),
        sa.Column('loggedin_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username'),
        sa.UniqueConstraint('email')
    )

    # Create sessions table
    op.create_table('sessions',
        sa.Column('id', sa.Text(), nullable=False),
        sa.Column('data', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_sessions', 'sessions', ['id', 'created_at'])


def downgrade():
    # Drop tables in reverse order
    op.drop_table('sessions')
    op.drop_table('users')
    op.drop_table('roles')
    op.drop_table('bounces')
    op.drop_table('settings')
    op.drop_table('link_clicks')
    op.drop_table('links')
    op.drop_table('campaign_media')
    op.drop_table('media')
    op.drop_table('campaign_views')
    op.drop_table('campaign_lists')
    op.drop_table('subscriber_lists')
    op.drop_table('campaigns')
    op.drop_table('subscribers')
    op.drop_table('lists')
    op.drop_table('templates')