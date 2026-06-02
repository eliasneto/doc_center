from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import path

from apps.core.api_views import session_end, session_heartbeat, session_start
from apps.core.report_views import AdminUsageReportView, GestaoUsageReportView
from apps.accounts.admin_views import (
    AdminFolderCreateView,
    AdminFolderEditView,
    AdminFoldersListView,
    AdminGroupCreateView,
    AdminGroupEditView,
    AdminGroupsListView,
    AdminSectorCreateView,
    AdminSectorEditView,
    AdminSectorsListView,
    AdminUserCreateView,
    AdminUserEditView,
    AdminUsersListView,
)
from apps.accounts.views import (
    AdminHomeView,
    DashboardHomeView,
    DocControlLoginView,
    RootRedirectView,
)
from apps.training.views import (
    GestaoTrainingCreateView,
    GestaoTrainingEditView,
    GestaoTrainingProgressView,
    GestaoTrainingPublishView,
    GestaoTrainingsListView,
    TrainingDetailView,
    TrainingHomeView,
    TrainingModuleCompleteView,
    TrainingModuleView,
)
from apps.forms.views import (
    FormDetailView,
    FormsHomeView,
    GestaoFormCreateView,
    GestaoFormEditView,
    GestaoFormPublishView,
    GestaoFormResponsesView,
    GestaoFormsListView,
)
from apps.documents.views import (
    DocumentAcceptView,
    DocumentApprovePublicationView,
    DocumentApproveUnpublishView,
    DocumentPublicReaderView,
    DocumentRequestPublicationView,
    DocumentRequestUnpublishView,
    DocumentsTreeView,
    GestaoDocumentEditorCreateView,
    GestaoDocumentEditorEditView,
    GestaoDocumentPreviewView,
    GestaoHomeView,
    SystemManagerDocumentAttachmentUploadView,
    SystemManagerDocumentCreateView,
    SystemManagerDocumentDetailView,
    SystemManagerDocumentLinkOptionsView,
    SystemManagerDocumentsListView,
)

urlpatterns = [
    path('', RootRedirectView.as_view(), name='root'),
    path('app/', DashboardHomeView.as_view(), name='dashboard-home'),
    path('app/documents/', DocumentsTreeView.as_view(), name='documents-tree'),
    path('app/documentos/<slug:slug>/', DocumentPublicReaderView.as_view(), name='document-public-reader'),
    path('app/system-manager/documents/<int:document_id>/solicitar-publicacao/', DocumentRequestPublicationView.as_view(), name='document-request-publication'),
    path('app/system-manager/documents/<int:document_id>/publicar/', DocumentApprovePublicationView.as_view(), name='document-approve-publication'),
    path('app/system-manager/documents/<int:document_id>/solicitar-retirada/', DocumentRequestUnpublishView.as_view(), name='document-request-unpublish'),
    path('app/system-manager/documents/<int:document_id>/aprovar-retirada/', DocumentApproveUnpublishView.as_view(), name='document-approve-unpublish'),
    path('app/documentos/<slug:slug>/aceitar/', DocumentAcceptView.as_view(), name='document-accept'),
    path('app/formularios/', FormsHomeView.as_view(), name='forms-home'),
    path('app/formularios/<slug:slug>/', FormDetailView.as_view(), name='form-detail'),
    path('app/gestao/', GestaoHomeView.as_view(), name='gestao-home'),
    path('app/gestao/documentos/criar/', GestaoDocumentEditorCreateView.as_view(), name='gestao-document-create'),
    path('app/gestao/documentos/<int:document_id>/editar/', GestaoDocumentEditorEditView.as_view(), name='gestao-document-edit'),
    path('app/gestao/documentos/<int:document_id>/visualizar/', GestaoDocumentPreviewView.as_view(), name='gestao-document-preview'),
    path('app/gestao/formularios/', GestaoFormsListView.as_view(), name='gestao-forms'),
    path('app/gestao/formularios/criar/', GestaoFormCreateView.as_view(), name='gestao-form-create'),
    path('app/gestao/formularios/<int:form_id>/editar/', GestaoFormEditView.as_view(), name='gestao-form-edit'),
    path('app/gestao/formularios/<int:form_id>/publicar/', GestaoFormPublishView.as_view(), name='gestao-form-publish'),
    path('app/gestao/formularios/<int:form_id>/respostas/', GestaoFormResponsesView.as_view(), name='gestao-form-responses'),
    path('app/treinamentos/', TrainingHomeView.as_view(), name='training-home'),
    path('app/treinamentos/<slug:slug>/', TrainingDetailView.as_view(), name='training-detail'),
    path('app/treinamentos/<slug:slug>/modulos/<int:module_id>/', TrainingModuleView.as_view(), name='training-module'),
    path('app/treinamentos/<slug:slug>/modulos/<int:module_id>/concluir/', TrainingModuleCompleteView.as_view(), name='training-module-complete'),
    path('app/gestao/treinamentos/', GestaoTrainingsListView.as_view(), name='gestao-trainings'),
    path('app/gestao/treinamentos/criar/', GestaoTrainingCreateView.as_view(), name='gestao-training-create'),
    path('app/gestao/treinamentos/<int:training_id>/editar/', GestaoTrainingEditView.as_view(), name='gestao-training-edit'),
    path('app/gestao/treinamentos/<int:training_id>/publicar/', GestaoTrainingPublishView.as_view(), name='gestao-training-publish'),
    path('app/gestao/treinamentos/<int:training_id>/progresso/', GestaoTrainingProgressView.as_view(), name='gestao-training-progress'),
    path('app/gestao/relatorios/uso/', GestaoUsageReportView.as_view(), name='gestao-usage-report'),
    path('app/administrador/relatorios/uso/', AdminUsageReportView.as_view(), name='admin-usage-report'),
    path('api/sessoes/iniciar/', session_start, name='api-session-start'),
    path('api/sessoes/<int:session_id>/encerrar/', session_end, name='api-session-end'),
    path('api/sessoes/<int:session_id>/heartbeat/', session_heartbeat, name='api-session-heartbeat'),
    path('app/administrador/', AdminHomeView.as_view(), name='admin-home'),
    path('app/administrador/grupos/', AdminGroupsListView.as_view(), name='admin-groups'),
    path('app/administrador/grupos/criar/', AdminGroupCreateView.as_view(), name='admin-group-create'),
    path('app/administrador/grupos/<int:group_id>/editar/', AdminGroupEditView.as_view(), name='admin-group-edit'),
    path('app/administrador/usuarios/', AdminUsersListView.as_view(), name='admin-users'),
    path('app/administrador/usuarios/criar/', AdminUserCreateView.as_view(), name='admin-user-create'),
    path('app/administrador/usuarios/<int:user_id>/editar/', AdminUserEditView.as_view(), name='admin-user-edit'),
    path('app/administrador/pastas/', AdminFoldersListView.as_view(), name='admin-folders'),
    path('app/administrador/pastas/criar/', AdminFolderCreateView.as_view(), name='admin-folder-create'),
    path('app/administrador/pastas/<int:folder_id>/editar/', AdminFolderEditView.as_view(), name='admin-folder-edit'),
    path('app/administrador/setores/', AdminSectorsListView.as_view(), name='admin-sectors'),
    path('app/administrador/setores/criar/', AdminSectorCreateView.as_view(), name='admin-sector-create'),
    path('app/administrador/setores/<int:sector_id>/editar/', AdminSectorEditView.as_view(), name='admin-sector-edit'),
    path(
        'app/system-manager/documents/',
        SystemManagerDocumentsListView.as_view(),
        name='system-manager-documents',
    ),
    path(
        'app/system-manager/documents/create/',
        SystemManagerDocumentCreateView.as_view(),
        name='system-manager-document-create',
    ),
    path(
        'app/system-manager/documents/attachment-upload/',
        SystemManagerDocumentAttachmentUploadView.as_view(),
        name='system-manager-document-attachment-upload',
    ),
    path(
        'app/system-manager/documents/link-options/',
        SystemManagerDocumentLinkOptionsView.as_view(),
        name='system-manager-document-link-options',
    ),
    path(
        'app/system-manager/documents/<int:document_id>/',
        SystemManagerDocumentDetailView.as_view(),
        name='system-manager-document-detail',
    ),
    path('login/', DocControlLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
