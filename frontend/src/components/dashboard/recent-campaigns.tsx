import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Badge } from "@/components/ui/badge"
import { formatDistanceToNow } from "date-fns"

interface Campaign {
  id: string
  name: string
  status: string
  sent: number
  created_at: string
}

interface RecentCampaignsProps {
  campaigns: Campaign[]
}

function getStatusColor(status: string) {
  switch (status) {
    case 'running':
      return 'bg-green-100 text-green-800'
    case 'completed':
      return 'bg-blue-100 text-blue-800'
    case 'draft':
      return 'bg-gray-100 text-gray-800'
    case 'paused':
      return 'bg-yellow-100 text-yellow-800'
    default:
      return 'bg-gray-100 text-gray-800'
  }
}

export function RecentCampaigns({ campaigns }: RecentCampaignsProps) {
  return (
    <div className="space-y-8">
      {campaigns.map((campaign) => (
        <div key={campaign.id} className="flex items-center">
          <Avatar className="h-9 w-9">
            <AvatarFallback>
              {campaign.name.substring(0, 2).toUpperCase()}
            </AvatarFallback>
          </Avatar>
          <div className="ml-4 space-y-1">
            <p className="text-sm font-medium leading-none">{campaign.name}</p>
            <div className="flex items-center space-x-2">
              <Badge className={getStatusColor(campaign.status)}>
                {campaign.status}
              </Badge>
              <p className="text-sm text-muted-foreground">
                {campaign.sent > 0 ? `${campaign.sent} sent` : 'Not sent'}
              </p>
            </div>
          </div>
          <div className="ml-auto font-medium text-sm text-muted-foreground">
            {formatDistanceToNow(new Date(campaign.created_at), { addSuffix: true })}
          </div>
        </div>
      ))}
    </div>
  )
}