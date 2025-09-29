def filter_project(queryset, params):
    title = params.get('title')
    is_deleted = params.get('is_deleted')

    if title:
        queryset = queryset.filter(title__icontains=title)
    if is_deleted is not None:
        queryset = queryset.filter(is_deleted=is_deleted.lower() == 'true')
    return queryset


def filter_task(queryset, params):
    title = params.get('title')
    priority = params.get('priority')
    is_deleted = params.get('is_deleted')
    if title:
        queryset = queryset.filter(title__icontains=title)
    if priority:
        queryset = queryset.filter(priority=priority)
    if is_deleted is not None:
        queryset = queryset.filter(is_deleted=is_deleted.lower() == 'true')
    return queryset
